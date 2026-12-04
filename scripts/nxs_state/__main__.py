from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, cast

from scripts.nxs_control.core import (
    REOPEN_TRANSITION,
    ControlError,
    indexed,
    iso_now,
    load_json,
    next_allowed_execution,
    repository_root,
    transition_allowed,
    validate_invariants,
    write_json,
)
from scripts.nxs_control.obligations import require_closure_obligations
from scripts.nxs_control.transaction_scope import controlled


def _apply_reopen(root: Path, phase_id: str, state: dict[str, Any]) -> None:
    """Clear a phase's READY/GO closure state so a corrective delta can be revalidated."""
    state["completed_phases"] = [p for p in state["completed_phases"] if p != phase_id]
    state["active_phase"] = phase_id
    registry = indexed(load_json(root / ".nxs/phase-registry.json")["phases"], "phase")
    state["current_phase"] = {
        "id": phase_id,
        "status": "VALIDATING",
        "decision": "PENDING",
        "branch": registry[phase_id]["branch"],
        "implementation_commit": None,
        "closure_commit": None,
    }
    readiness_path = root / ".nxs/readiness.json"
    readiness = load_json(readiness_path)
    readiness["phases"] = [e for e in readiness["phases"] if e["phase"] != phase_id]
    write_json(readiness_path, readiness)


@controlled(write=True)
def transition(phase_id: str, target: str, *, root: Path | None = None) -> None:
    root = root or repository_root()
    validate_invariants(root)
    registry_path = root / ".nxs/phase-registry.json"
    registry = load_json(registry_path)
    phases = indexed(cast(list[dict[str, Any]], registry["phases"]), "phase")
    if phase_id not in phases:
        raise ControlError(f"unknown phase {phase_id}")
    state = load_json(root / ".nxs/project-state.json")
    reservation = state.get("suspension_reservation")
    if reservation is not None and phase_id != reservation["correction_phase"]:
        raise ControlError("transition excluded by suspension reservation")
    if reservation is not None and target == "READY":
        raise ControlError(
            "reserved correction requires certified close, not direct READY transition"
        )
    phase = phases[phase_id]
    current = cast(str, phase["status"])
    if not transition_allowed(current, target):
        raise ControlError(f"invalid transition {current} -> {target}")
    if target == "READY":
        require_closure_obligations(root, phase_id)
    is_reopen = (current, target) == REOPEN_TRANSITION
    if is_reopen:
        # Reject before touching readiness, manifests, registry or project state.
        state = load_json(root / ".nxs/project-state.json")
        active = state["active_phase"]
        if active is not None:
            raise ControlError(f"conflicting active phase {active}")
        lock = load_json(root / ".nxs/execution-lock.json")
        if lock["state"] == "ACTIVE":
            raise ControlError(f"execution lock is held by {lock['phase']}")
        for dependent_id, dependent in phases.items():
            if dependent["status"] == "READY" and phase_id in dependent["dependencies"]:
                raise ControlError(f"cannot reopen {phase_id}: READY dependent {dependent_id}")
    decision = (
        "GO" if target == "READY" else "NO_GO" if target in {"FAILED", "BLOCKED"} else "PENDING"
    )
    phase["status"] = target
    phase["decision"] = decision
    manifest_path = root / f".nxs/phases/{phase_id}.json"
    manifest = load_json(manifest_path) if manifest_path.exists() else None
    if manifest is not None:
        manifest["status"] = target
        manifest["decision"] = decision
        if is_reopen:
            manifest["implementation_commit"] = None
            manifest["closure_commit"] = None
            manifest["timestamps"]["closed_at"] = None
    state_path = root / ".nxs/project-state.json"
    state = load_json(state_path)
    if state["current_phase"]["id"] == phase_id:
        state["current_phase"]["status"] = target
        state["current_phase"]["decision"] = decision
    if is_reopen:
        _apply_reopen(root, phase_id, state)
    if target == "BLOCKED" and phase_id not in state["blocked_phases"]:
        state["blocked_phases"] = sorted({*state["blocked_phases"], phase_id})
    if target != "BLOCKED":
        state["blocked_phases"] = [b for b in state["blocked_phases"] if b != phase_id]
    state["next_allowed_execution"] = next_allowed_execution(
        root, registry_list=cast(list[dict[str, Any]], registry["phases"]), state=state
    )
    state["last_updated_at"] = iso_now()
    write_json(registry_path, registry)
    if manifest is not None:
        write_json(manifest_path, manifest)
    write_json(state_path, state)
    validate_invariants(root)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase")
    parser.add_argument("target")
    arguments = parser.parse_args()
    try:
        transition(arguments.phase, arguments.target)
    except ControlError as exc:
        print(f"NXS STATE TRANSITION: REJECTED\nREASON: {exc}")
        return 2
    print(f"NXS STATE TRANSITION: ACCEPTED\nPHASE: {arguments.phase}\nSTATUS: {arguments.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
