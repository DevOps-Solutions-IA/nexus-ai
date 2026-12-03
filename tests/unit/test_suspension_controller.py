"""Disposable repository tests for internal controller; synthetic custody and authority."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path

import pytest

from scripts.nxs_close.__main__ import close
from scripts.nxs_control import suspension as control
from scripts.nxs_control.core import ControlError, git, load_json, validate_invariants
from scripts.nxs_guard.lock import acquire
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition
from tests.unit.test_lifecycle import PHASE_BRANCH, _advance_to_ready

PHASE = "NXS-P02"
CORRECTION = "NXS-P01"
IDENTITY = "d" * 32


@contextmanager
def synthetic_custody(root, request):
    yield


def request(root, operation):
    return {
        "operation": operation,
        "id": IDENTITY,
        "phase": PHASE,
        "correction_phase": CORRECTION,
        "actor": "codex",
        "pr": 7,
        "source_commit": git(root, "rev-parse", "HEAD"),
        "snapshot_sha256": control.request_digest(control.snapshot(root, PHASE, CORRECTION)),
        "checkpoint_sha256": "e" * 64,
    }


@pytest.fixture
def active(lifecycle_repo, checkout, seed_evidence, commit_all, monkeypatch):
    root = lifecycle_repo
    _advance_to_ready(root, CORRECTION, checkout, seed_evidence, commit_all)
    commit_all("synthetic first closure")
    checkout(PHASE_BRANCH[PHASE])
    start(PHASE, "codex", root=root)
    commit_all("synthetic checkpoint")
    monkeypatch.setattr(control, "require_owner_review", lambda *_: None)
    monkeypatch.setattr(
        "scripts.nxs_control.fresh_closure.require_github_authority", lambda *_: None
    )
    return root


def test_suspend_resume_transaction_preserves_history(active: Path, seed_evidence, commit_all):
    original = control.snapshot(active, PHASE, CORRECTION)
    control.suspend(active, request(active, "suspend"), custody=synthetic_custody)
    history = active / f".nxs/suspension-{IDENTITY}.json"
    assert load_json(history)["before"] == original
    old = history.read_bytes()
    validate_invariants(active)
    commit_all("synthetic suspension")
    git(active, "switch", "-C", PHASE_BRANCH[CORRECTION])
    transition(CORRECTION, "VALIDATING", root=active)
    acquire(active, CORRECTION, "codex")
    sha = commit_all("synthetic corrective implementation")
    seed_evidence(CORRECTION)
    close(CORRECTION, sha, root=active)
    commit_all("synthetic corrective closure")
    git(active, "switch", "-C", PHASE_BRANCH[PHASE])
    from scripts.nxs_control.core import write_json
    from scripts.nxs_control.fresh_closure import require_fresh_closure

    readiness_path = active / ".nxs/readiness.json"
    good = readiness_path.read_bytes()
    readiness = load_json(readiness_path)
    next(item for item in readiness["phases"] if item["phase"] == CORRECTION)["test_count"] += 1
    write_json(readiness_path, readiness)
    with pytest.raises(ControlError, match="readiness record disagrees"):
        require_fresh_closure(active, CORRECTION, original[f"phases/{CORRECTION}.json"])
    readiness_path.write_bytes(good)
    req = request(active, "resume")
    control.resume(active, req, custody=synthetic_custody)
    state = load_json(active / ".nxs/project-state.json")
    assert state["active_phase"] == PHASE
    assert "suspension_reservation" not in state
    assert history.read_bytes() == old
    assert load_json(active / f".nxs/phases/{PHASE}.json") == original[f"phases/{PHASE}.json"]
    assert (active / f".nxs/resumption-{IDENTITY}.json").is_file()
    validate_invariants(active)
    commit_all("synthetic resume")
    with pytest.raises(ControlError):
        control.resume(
            active,
            request(active, "resume"),
            custody=synthetic_custody,
        )


@pytest.mark.parametrize("reason", ["stale", "actor", "custody"])
def test_rejected_suspend_no_mutation(active, reason):
    req = request(active, "suspend")

    @contextmanager
    def blocked(root, value):
        raise ControlError("live worker")
        yield

    if reason == "stale":
        req["snapshot_sha256"] = "0" * 64
    elif reason == "actor":
        req["actor"] = "foreign"
    before = {p: p.read_bytes() for p in (active / ".nxs").rglob("*.json")}
    with pytest.raises(ControlError):
        control.suspend(active, req, custody=blocked if reason == "custody" else synthetic_custody)
    assert all(p.read_bytes() == v for p, v in before.items())
    assert not (active / f".nxs/suspension-{IDENTITY}.json").exists()


def test_resume_without_fresh_correction_rejects(active, commit_all):
    control.suspend(active, request(active, "suspend"), custody=synthetic_custody)
    commit_all("synthetic suspension")
    before = {p: p.read_bytes() for p in (active / ".nxs").rglob("*.json")}
    with pytest.raises(ControlError):
        control.resume(
            active,
            request(active, "resume"),
            custody=synthetic_custody,
        )
    assert all(p.read_bytes() == v for p, v in before.items())


def test_suspend_crash_recovers_reservation_and_history(active):
    import multiprocessing
    import os

    from scripts.nxs_control import transaction as tx

    req = request(active, "suspend")
    original = tx._replace

    def child():
        def interrupted(path, data):
            original(path, data)
            if path.name == "intent.json":
                os._exit(81)

        tx._replace = interrupted
        control.suspend(active, req, custody=synthetic_custody)

    proc = multiprocessing.get_context("fork").Process(target=child)
    proc.start()
    proc.join(10)
    assert proc.exitcode == 81
    with pytest.raises(ControlError, match="requires recovery"):
        validate_invariants(active)
    with pytest.raises(ControlError, match="qualified suspension recovery"):
        tx.recover(active)
    import hashlib
    import json

    journal = tx.journal_directory(active) / "intent.json"
    raw = journal.read_bytes()
    identity = json.loads(raw)["id"]
    before = {p: p.read_bytes() for p in (active / ".nxs").rglob("*.json")}

    @contextmanager
    def denied(root, expected, digest):
        raise ControlError("custody unavailable")
        yield

    with pytest.raises(ControlError, match="custody unavailable"):
        tx.recover(active, expected_id=identity, suspension_authority=denied)
    assert journal.read_bytes() == raw
    assert all(p.read_bytes() == data for p, data in before.items())

    @contextmanager
    def authorized(root, expected, digest):
        assert root == active
        assert expected == identity
        assert digest == hashlib.sha256(raw).hexdigest()
        yield

    assert tx.recover(active, expected_id=identity, suspension_authority=authorized)
    assert not tx.recover(active)
    validate_invariants(active)
    state = load_json(active / ".nxs/project-state.json")
    assert state["suspension_reservation"]["id"] == IDENTITY
    assert (active / f".nxs/suspension-{IDENTITY}.json").is_file()
    assert state["active_phase"] is None
