"""Actual filesystem journal tests in disposable Git repositories."""

from __future__ import annotations

import multiprocessing as mp
from pathlib import Path

import pytest

from scripts.nxs_control import transaction as tx
from scripts.nxs_control.core import ControlError

NAMES = (".nxs/project-state.json", ".nxs/execution-lock.json", ".nxs/phase-registry.json")


def _publish(root: Path, boundary: int) -> None:
    import os

    original = tx._replace
    count = 0

    def interrupted(path: Path, data: bytes) -> None:
        nonlocal count
        original(path, data)
        count += 1
        if count == boundary:
            os._exit(81)

    tx._replace = interrupted
    with tx.fence(root) as directory:
        before = {name: (root / name).read_bytes() for name in NAMES}
        after = {name: data + b" " for name, data in before.items()}
        tx.publish_locked(root, directory, before, after)


@pytest.mark.parametrize("boundary", [1, 2, 3, 4])
def test_crash_then_recover(lifecycle_repo: Path, boundary: int) -> None:
    before = {name: (lifecycle_repo / name).read_bytes() for name in NAMES}
    proc = mp.get_context("fork").Process(target=_publish, args=(lifecycle_repo, boundary))
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    with pytest.raises(ControlError, match="requires recovery"), tx.fence(lifecycle_repo):
        pass
    assert tx.recover(lifecycle_repo)
    assert not tx.recover(lifecycle_repo)
    assert all((lifecycle_repo / name).read_bytes() == data + b" " for name, data in before.items())
    assert len(list(tx.journal_directory(lifecycle_repo).glob("receipt-*.json"))) == 1


def test_shared_and_exclusive_fence(lifecycle_repo: Path) -> None:
    with tx.fence(lifecycle_repo):
        with pytest.raises(ControlError, match="busy"), tx.fence(lifecycle_repo):
            pass
        with pytest.raises(ControlError, match="busy"), tx.fence(lifecycle_repo, shared=True):
            pass


def test_recovery_refuses_divergence(lifecycle_repo: Path) -> None:
    proc = mp.get_context("fork").Process(target=_publish, args=(lifecycle_repo, 2))
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    (lifecycle_repo / NAMES[1]).write_bytes(b"external")
    before = {name: (lifecycle_repo / name).read_bytes() for name in NAMES}
    with pytest.raises(ControlError, match="divergence"):
        tx.recover(lifecycle_repo)
    assert all((lifecycle_repo / name).read_bytes() == data for name, data in before.items())


def _interrupt_start(root: Path) -> None:
    import os

    from scripts.nxs_start.__main__ import start

    original = tx._replace
    count = 0

    def interrupted(path: Path, data: bytes) -> None:
        nonlocal count
        original(path, data)
        count += 1
        if count == 3:
            os._exit(81)

    tx._replace = interrupted
    start("NXS-P01", "synthetic", root=root)


def test_real_start_recovers_and_blocks_guard(lifecycle_repo: Path) -> None:
    from scripts.nxs_control.core import evaluate_guard, load_json, validate_invariants

    proc = mp.get_context("fork").Process(target=_interrupt_start, args=(lifecycle_repo,))
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    with pytest.raises(ControlError, match="requires recovery"):
        evaluate_guard(lifecycle_repo, "NXS-P01")
    assert tx.recover(lifecycle_repo)
    validate_invariants(lifecycle_repo)
    assert load_json(lifecycle_repo / ".nxs/project-state.json")["active_phase"] == "NXS-P01"
    assert load_json(lifecycle_repo / ".nxs/execution-lock.json")["actor"] == "synthetic"


def test_cross_worktree_exclusion_and_wrong_worktree_recovery(
    lifecycle_repo: Path, tmp_path: Path
) -> None:
    from scripts.nxs_control.core import git

    other = tmp_path / "second-worktree"
    git(lifecycle_repo, "worktree", "add", "--detach", str(other), "HEAD")
    assert tx.journal_directory(other) == tx.journal_directory(lifecycle_repo)
    with tx.fence(lifecycle_repo), pytest.raises(ControlError, match="busy"), tx.fence(other):
        pass
    proc = mp.get_context("fork").Process(target=_publish, args=(lifecycle_repo, 2))
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    with pytest.raises(ControlError, match="worktree or HEAD changed"):
        tx.recover(other)
    assert tx.recover(lifecycle_repo)


def test_failed_validation_discards_staged_writes(
    lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts.nxs_start import __main__ as start_module

    real = start_module.validate_invariants
    count = 0

    def fail_last(root: Path) -> None:
        nonlocal count
        count += 1
        real(root)
        if count == 2:
            raise ControlError("injected proposed state rejection")

    monkeypatch.setattr(start_module, "validate_invariants", fail_last)
    before = {p: p.read_bytes() for p in (lifecycle_repo / ".nxs").rglob("*.json")}
    with pytest.raises(ControlError, match="proposed state rejection"):
        start_module.start("NXS-P01", "synthetic", root=lifecycle_repo)
    assert all(p.read_bytes() == data for p, data in before.items())
    assert not (tx.journal_directory(lifecycle_repo) / "intent.json").exists()


def _interrupt_matrix(root: Path) -> None:
    import os

    from scripts.nxs_matrix.__main__ import record_matrix

    original = tx._replace

    def interrupted(path: Path, data: bytes) -> None:
        original(path, data)
        if path.name == "intent.json":
            os._exit(81)

    tx._replace = interrupted
    record_matrix(root, "NXS-P01")


def test_matrix_recovery_and_explicit_identity(
    lifecycle_repo, seed_evidence, commit_all, monkeypatch, capsys
):
    import json

    from scripts.nxs_control.evidence_integrity import require_evidence_integrity
    from scripts.nxs_start.__main__ import start
    from scripts.nxs_state.__main__ import transition
    from scripts.nxs_transaction.__main__ import main

    start("NXS-P01", "synthetic", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    proc = mp.get_context("fork").Process(target=_interrupt_matrix, args=(lifecycle_repo,))
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    monkeypatch.chdir(lifecycle_repo)
    assert main(["status"]) == 0
    pending = json.loads(capsys.readouterr().out)
    assert pending["state"] == "PENDING"
    assert main(["recover", "--expected-id", "0" * 32]) == 2
    assert main(["recover"]) == 2
    assert main(["recover", "--expected-id", pending["id"]]) == 0
    assert not tx.recover(lifecycle_repo)
    require_evidence_integrity(lifecycle_repo / ".nxs/evidence/NXS-P01", "NXS-P01", candidate)
