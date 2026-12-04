"""Fixture-only reservation projection; no operational suspension authority."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.nxs_control.core import (
    ControlError,
    eligible_phases,
    evaluate_guard,
    load_json,
    next_allowed_execution,
    validate_invariants,
    write_json,
)
from scripts.nxs_guard import lock
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition
from tests.unit.test_lifecycle import PHASE_BRANCH, _advance_to_ready


@pytest.fixture
def reserved(lifecycle_repo, checkout, seed_evidence, commit_all):
    root = lifecycle_repo
    _advance_to_ready(root, "NXS-P01", checkout, seed_evidence, commit_all)
    checkout(PHASE_BRANCH["NXS-P02"])
    start("NXS-P02", "codex", root=root)
    transition("NXS-P02", "BLOCKED", root=root)
    lock.release(root, "NXS-P02")
    path = root / ".nxs/project-state.json"
    state = load_json(path)
    state["active_phase"] = None
    state["suspension_reservation"] = {
        "id": "a" * 32,
        "suspended_phase": "NXS-P02",
        "correction_phase": "NXS-P01",
        "checkpoint_sha256": "b" * 64,
        "source_commit": "c" * 40,
        "actor": "codex",
    }
    state["next_allowed_execution"] = next_allowed_execution(root, state=state)
    write_json(path, state)
    validate_invariants(root)
    return root


def test_reserved_admission_and_direct_transitions_fail_closed(reserved: Path):
    assert eligible_phases(reserved) == []
    for phase in ("NXS-P02", "NXS-P03"):
        before = {p: p.read_bytes() for p in (reserved / ".nxs").rglob("*.json")}
        assert evaluate_guard(reserved, phase, PHASE_BRANCH[phase]).result == "BLOCK"
        with pytest.raises(ControlError, match="reservation"):
            transition(phase, "READY_TO_EXECUTE", root=reserved)
        with pytest.raises(ControlError, match="reservation"):
            lock.acquire(reserved, phase, "codex")
        assert all(p.read_bytes() == data for p, data in before.items())


def test_correction_keeps_reservation_even_when_failed(reserved: Path, checkout):
    checkout(PHASE_BRANCH["NXS-P01"])
    transition("NXS-P01", "VALIDATING", root=reserved)
    lock.acquire(reserved, "NXS-P01", "codex")
    assert evaluate_guard(reserved, "NXS-P01").result == "PASS"
    with pytest.raises(ControlError, match="certified close"):
        transition("NXS-P01", "READY", root=reserved)
    transition("NXS-P01", "FAILED", root=reserved)
    assert evaluate_guard(reserved, "NXS-P02", PHASE_BRANCH["NXS-P02"]).result == "BLOCK"
    validate_invariants(reserved)


def test_inconsistent_reservation_rejected(reserved: Path):
    path = reserved / ".nxs/project-state.json"
    state = load_json(path)
    state["suspension_reservation"]["correction_phase"] = "NXS-P03"
    write_json(path, state)
    with pytest.raises(ControlError, match="direct dependency"):
        validate_invariants(reserved)
