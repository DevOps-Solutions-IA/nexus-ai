from __future__ import annotations

import multiprocessing as mp
import os
import subprocess
import sys

import pytest

from scripts.nxs_control.worker_custody import CustodyBlocked, lease


@pytest.fixture
def scope(tmp_path):
    directory = tmp_path / "scope"
    directory.mkdir(mode=0o700)
    return directory


def _worker(directory, ready, release):
    with lease(directory, exclusive=False):
        ready.set()
        release.wait(15)


def test_live_worker_blocks_suspension(scope):
    ctx = mp.get_context("fork")
    ready, release = ctx.Event(), ctx.Event()
    worker = ctx.Process(target=_worker, args=(scope, ready, release))
    worker.start()
    try:
        assert ready.wait(5)
        with pytest.raises(CustodyBlocked, match="active"), lease(scope, exclusive=True):
            pass
        with lease(scope, exclusive=False):
            pass
    finally:
        release.set()
        worker.join(5)
    assert worker.exitcode == 0
    with (
        lease(scope, exclusive=True),
        pytest.raises(CustodyBlocked, match="active"),
        lease(scope, exclusive=False),
    ):
        pass


def test_inherited_fd_survives_supervisor_exit(scope):
    # The test's child waits on a pipe. No signal is sent to unrelated processes.
    read_fd, write_fd = os.pipe()
    child = None
    try:
        with lease(scope, exclusive=False) as fd:
            child = subprocess.Popen(  # noqa: S603 - fixed test interpreter and fixture pipe
                [sys.executable, "-c", "import os,sys; os.read(int(sys.argv[1]),1)", str(read_fd)],
                pass_fds=(fd, read_fd),
            )
        # The supervisor's lease is closed; the worker still owns the inherited fd.
        with pytest.raises(CustodyBlocked, match="active"), lease(scope, exclusive=True):
            pass
        os.write(write_fd, b"x")
        assert child.wait(timeout=5) == 0
        with lease(scope, exclusive=True):
            pass
    finally:
        os.close(read_fd)
        os.close(write_fd)
        if child is not None:
            child.wait(timeout=5)


def test_exclusive_prevents_new_worker(scope):
    with lease(scope, exclusive=True):
        ctx = mp.get_context("spawn")
        proc = ctx.Process(target=_attempt_worker, args=(scope,))
        proc.start()
        proc.join(5)
        assert proc.exitcode == 0


def _attempt_worker(scope):
    try:
        with lease(scope, exclusive=False):
            raise AssertionError("worker admitted during exclusive custody")
    except CustodyBlocked:
        return


def test_invalid_scope_permissions(scope):
    scope.chmod(0o755)
    with pytest.raises(CustodyBlocked, match="private"), lease(scope, exclusive=True):
        pass


def test_symlink_fence_rejected(scope):
    target = scope / "unrelated"
    target.write_bytes(b"unchanged")
    (scope / "workers.fence").symlink_to(target)
    with pytest.raises(OSError), lease(scope, exclusive=True):
        pass
    assert target.read_bytes() == b"unchanged"


def test_gate_cannot_start_during_exclusive_custody(lifecycle_repo):
    from scripts.nxs_control.worker_custody import repository_worker_lease
    from scripts.nxs_gate.__main__ import run_gate

    with (
        repository_worker_lease(lifecycle_repo, exclusive=True),
        pytest.raises(CustodyBlocked, match="active"),
    ):
        run_gate(lifecycle_repo, "NXS-P01")
    assert not (lifecycle_repo / ".nxs/evidence/NXS-P01/quality-gates.json").exists()


def test_gate_passes_lease_to_each_command(lifecycle_repo, monkeypatch):
    from scripts.nxs_control.worker_custody import repository_worker_lease
    from scripts.nxs_gate import __main__ as gate

    real_run = subprocess.run
    commands = []

    def run(command, **kwargs):
        if command[0] == "git":
            return real_run(command, **kwargs)
        fds = kwargs["pass_fds"]
        assert len(fds) == 1
        os.fstat(fds[0])
        with (
            pytest.raises(CustodyBlocked, match="active"),
            repository_worker_lease(lifecycle_repo, exclusive=True),
        ):
            pass
        commands.append(command)
        return subprocess.CompletedProcess(command, 1, stdout="", stderr="synthetic failure")

    monkeypatch.setattr(subprocess, "run", run)
    assert gate.run_gate(lifecycle_repo, "NXS-P01")["result"] == "FAIL"
    from scripts.nxs_control.regression_producer import COLLECTION_COMMAND

    assert len(commands) == len(gate.COMMANDS) + 1
    assert tuple(commands[0][:-1]) == COLLECTION_COMMAND
    assert commands[0][-1].startswith("--nxs-family-report=")
    for command, (_, expected) in zip(commands[1:], gate.COMMANDS, strict=True):
        assert tuple(command[: len(expected)]) == expected
    with repository_worker_lease(lifecycle_repo, exclusive=True):
        pass


def test_repository_lease_is_shared_across_worktrees(lifecycle_repo, tmp_path):
    from scripts.nxs_control.core import git
    from scripts.nxs_control.worker_custody import repository_worker_lease

    other = tmp_path / "custody-worktree"
    git(lifecycle_repo, "worktree", "add", "--detach", str(other), "HEAD")
    with (
        repository_worker_lease(lifecycle_repo),
        pytest.raises(CustodyBlocked, match="active"),
        repository_worker_lease(other, exclusive=True),
    ):
        pass


def test_nested_cooperating_command_holds_lease(lifecycle_repo):
    """Exercise real nested subprocesses, not just a mocked pass_fds parameter."""
    from pathlib import Path

    from scripts.nxs_control.worker_custody import run_worker_command

    source = Path(__file__).resolve().parents[2]
    # Start the real Python children in the source checkout, while retaining
    # the independent fixture repository as the lease scope. Coverage's
    # relative omit patterns are resolved at interpreter startup.
    grandchild = (
        "import sys; from pathlib import Path; "
        "sys.path.insert(0,sys.argv[1]); "
        "from scripts.nxs_control.worker_custody import "
        "repository_worker_lease,CustodyBlocked; "
        "root=Path(sys.argv[2]); assert Path.cwd()==Path(sys.argv[1]); "
        "exec('try:\\n with repository_worker_lease(root,exclusive=True): pass"
        '\\nexcept CustodyBlocked: print("BLOCKED")'
        '\\nelse: raise AssertionError("lease missing")\')'
    )
    child = (
        "import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
        "assert Path.cwd()==Path(sys.argv[1]); "
        "from scripts.nxs_control.worker_custody import run_worker_command; "
        "r=run_worker_command(Path(sys.argv[2]),"
        "('/usr/bin/env','-C',sys.argv[1],sys.executable,'-c',"
        "sys.argv[3],sys.argv[1],sys.argv[2]),timeout=10); "
        "print(r.stdout); sys.exit(r.returncode)"
    )
    result = run_worker_command(
        lifecycle_repo,
        (
            "/usr/bin/env",
            "-C",
            str(source),
            sys.executable,
            "-c",
            child,
            str(source),
            str(lifecycle_repo),
            grandchild,
        ),
        timeout=15,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "BLOCKED"
    from scripts.nxs_control.worker_custody import repository_worker_lease

    with repository_worker_lease(lifecycle_repo, exclusive=True):
        pass
