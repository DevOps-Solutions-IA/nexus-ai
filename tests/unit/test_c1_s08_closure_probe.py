"""Diagnostic only: synthetic lifecycle repository, never canonical state."""

from scripts.nxs_close.__main__ import close
from scripts.nxs_guard.lock import acquire
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition


def test_reopen_rejects_stale_evidence(lifecycle_repo, seed_evidence, commit_all):
    import pytest

    from scripts.nxs_control.core import ControlError

    phase = "NXS-P01"
    start(phase, "codex", root=lifecycle_repo)
    transition(phase, "VALIDATING", root=lifecycle_repo)
    old = commit_all("synthetic first implementation")
    seed_evidence(phase)
    close(phase, old, root=lifecycle_repo)
    commit_all("synthetic first closure")
    transition(phase, "VALIDATING", root=lifecycle_repo)
    acquire(lifecycle_repo, phase, "codex")
    (lifecycle_repo / "synthetic-correction.txt").write_text("new source")
    new = commit_all("synthetic new implementation without new evidence")
    assert old != new
    before = {p: p.read_bytes() for p in (lifecycle_repo / ".nxs").rglob("*.json")}
    with pytest.raises(ControlError):
        close(phase, new, root=lifecycle_repo)
    assert all(p.read_bytes() == value for p, value in before.items())


def test_candidate_tree_rejects_source_drift(lifecycle_repo, git_head):
    import pytest

    from scripts.nxs_control.closure_evidence import require_candidate_tree
    from scripts.nxs_control.core import ControlError

    head = git_head()
    require_candidate_tree(lifecycle_repo, "NXS-P01", head)
    (lifecycle_repo / "untracked-source.py").write_text("changed")
    with pytest.raises(ControlError, match="source drift"):
        require_candidate_tree(lifecycle_repo, "NXS-P01", head)
    with pytest.raises(ControlError, match="not current HEAD"):
        require_candidate_tree(lifecycle_repo, "NXS-P01", "0" * 40)
