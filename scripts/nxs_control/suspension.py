"""Internal transactional suspension controller, not an enabled operational CLI.

A qualified custody verifier must be supplied by a future reviewed integration.
It must fence actual workers across the execution scope until publication ends.
Tests exercise this boundary using synthetic authority only.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import (
    ControlError,
    dependencies_ready,
    git,
    indexed,
    iso_now,
    load_json,
    next_allowed_execution,
    validate_invariants,
    write_json,
)
from scripts.nxs_control.fresh_closure import require_fresh_closure
from scripts.nxs_control.suspension_authority import request_digest, require_owner_review
from scripts.nxs_control.transaction_scope import controlled
from scripts.nxs_guard.lock import acquire, release

CustodyFence = Callable[[Path, dict[str, Any]], AbstractContextManager[None]]


def snapshot(root: Path, phase: str, correction: str) -> dict[str, Any]:
    nxs = root / ".nxs"
    return {
        name: load_json(nxs / name)
        for name in (
            "project-state.json",
            "phase-registry.json",
            "execution-lock.json",
            "readiness.json",
            "requirements.json",
            "deferred-obligations.json",
            f"phases/{phase}.json",
            f"phases/{correction}.json",
        )
    }


def _request(root: Path, request: dict[str, Any], operation: str) -> tuple[str, str, str]:
    required = {
        "operation",
        "id",
        "phase",
        "correction_phase",
        "actor",
        "source_commit",
        "pr",
        "snapshot_sha256",
        "checkpoint_sha256",
    }
    if set(request) != required or request["operation"] != operation:
        raise ControlError("invalid suspension request fields")
    for key, pattern in (
        ("id", r"[0-9a-f]{32}"),
        ("phase", r"NXS-P[0-9]{2}"),
        ("correction_phase", r"NXS-P[0-9]{2}"),
        ("source_commit", r"[0-9a-f]{40}"),
        ("snapshot_sha256", r"[0-9a-f]{64}"),
        ("checkpoint_sha256", r"[0-9a-f]{64}"),
    ):
        if not isinstance(request[key], str) or not re.fullmatch(pattern, request[key]):
            raise ControlError("invalid suspension request identity")
    if not isinstance(request["actor"], str) or not request["actor"].strip():
        raise ControlError("missing actor")
    if type(request["pr"]) is not int or request["pr"] <= 0:
        raise ControlError("missing authorization PR")
    phase, correction, identity = (str(request[k]) for k in ("phase", "correction_phase", "id"))
    if phase == correction:
        raise ControlError("suspension correction must be distinct")
    if git(root, "rev-parse", "HEAD") != request["source_commit"] or git(
        root, "status", "--porcelain"
    ):
        raise ControlError("exact clean source required")
    validate_invariants(root)
    if request_digest(snapshot(root, phase, correction)) != request["snapshot_sha256"]:
        raise ControlError("stale suspension snapshot")
    manifest = load_json(root / f".nxs/phases/{phase}.json")
    if git(root, "branch", "--show-current") != manifest["branch"]:
        raise ControlError("suspension requires registered branch")
    require_owner_review(root, request)
    return phase, correction, identity


@controlled(write=True)
def _suspend(root: Path, request: dict[str, Any]) -> None:
    phase, correction, identity = _request(root, request, "suspend")
    nxs = root / ".nxs"
    before = snapshot(root, phase, correction)
    state = before["project-state.json"]
    registry = before["phase-registry.json"]
    manifest = before[f"phases/{phase}.json"]
    phases = indexed(registry["phases"], "phase")
    lock = before["execution-lock.json"]
    if (
        state.get("suspension_reservation") is not None
        or state["active_phase"] != phase
        or state["current_phase"]["id"] != phase
        or phases[phase]["status"] != "BUILDING"
        or correction not in phases[phase]["dependencies"]
        or phases[correction]["status"] != "READY"
        or phases[correction]["decision"] != "GO"
    ):
        raise ControlError("invalid suspension lifecycle state")
    # A stale lock is not proof of worker absence. Require a completed, separately
    # authorized recovery or an exact matching actor lock under the custody fence.
    if lock["state"] == "ACTIVE" and (lock["phase"] != phase or lock["actor"] != request["actor"]):
        raise ControlError("suspension lock identity mismatch")
    history = nxs / f"suspension-{identity}.json"
    if history.exists() or (nxs / f"resumption-{identity}.json").exists():
        raise ControlError("suspension identity already consumed")
    # Read fresh independent copies; the archived state remains byte-semantically intact.
    archive = {
        "request": request,
        "request_sha256": request_digest(request),
        "before": snapshot(root, phase, correction),
    }
    write_json(history, archive)
    state["suspension_reservation"] = {
        "id": identity,
        "suspended_phase": phase,
        "correction_phase": correction,
        "checkpoint_sha256": request["checkpoint_sha256"],
        "source_commit": request["source_commit"],
        "actor": request["actor"],
    }
    state["active_phase"] = None
    state["current_phase"].update(status="BLOCKED", decision="NO_GO")
    state["blocked_phases"] = sorted(set(state["blocked_phases"] + [phase]))
    phases[phase].update(status="BLOCKED", decision="NO_GO")
    manifest.update(status="BLOCKED", decision="NO_GO")
    state["next_allowed_execution"] = next_allowed_execution(
        root, registry_list=registry["phases"], state=state
    )
    state["last_updated_at"] = iso_now()
    write_json(nxs / "project-state.json", state)
    write_json(nxs / "phase-registry.json", registry)
    write_json(nxs / f"phases/{phase}.json", manifest)
    release(root, phase)
    validate_invariants(root)


@controlled(write=True)
def _resume(root: Path, request: dict[str, Any]) -> None:
    phase, correction, identity = _request(root, request, "resume")
    nxs = root / ".nxs"
    state = load_json(nxs / "project-state.json")
    registry = load_json(nxs / "phase-registry.json")
    phases = indexed(registry["phases"], "phase")
    reservation = state.get("suspension_reservation")
    if not reservation or any(
        reservation[k] != v
        for k, v in {
            "id": identity,
            "suspended_phase": phase,
            "correction_phase": correction,
            "checkpoint_sha256": request["checkpoint_sha256"],
            "actor": request["actor"],
        }.items()
    ):
        raise ControlError("resume reservation mismatch")
    history = load_json(nxs / f"suspension-{identity}.json")
    original = history["request"]
    if (
        history["request_sha256"] != request_digest(original)
        or original["id"] != identity
        or original["checkpoint_sha256"] != reservation["checkpoint_sha256"]
        or original["source_commit"] != reservation["source_commit"]
        or original["snapshot_sha256"] != request_digest(history["before"])
    ):
        raise ControlError("suspension history mismatch")
    if (
        git(root, "merge-base", reservation["source_commit"], "HEAD")
        != reservation["source_commit"]
    ):
        raise ControlError("suspension source ancestry missing")
    if (
        state["active_phase"] is not None
        or state["current_phase"]["id"] != correction
        or load_json(nxs / "execution-lock.json")["state"] != "RELEASED"
        or phases[phase]["status"] != "BLOCKED"
        or not dependencies_ready(phases, phases[phase])
    ):
        raise ControlError("resume lifecycle prerequisites absent")
    prior = history["before"][f"phases/{correction}.json"]
    current = load_json(nxs / f"phases/{correction}.json")
    new_sha = current.get("implementation_commit")
    if (
        current["status"] != "READY"
        or current["decision"] != "GO"
        or not new_sha
        or new_sha == prior.get("implementation_commit")
    ):
        raise ControlError("corrective dependency is not freshly certified")
    require_fresh_closure(root, correction, prior)
    manifest = load_json(nxs / f"phases/{phase}.json")
    original_manifest = history["before"][f"phases/{phase}.json"]
    expected = {**original_manifest, "status": "BLOCKED", "decision": "NO_GO"}
    if manifest != expected:
        raise ControlError("suspended manifest changed")
    receipt = nxs / f"resumption-{identity}.json"
    if receipt.exists():
        raise ControlError("reservation already resumed")
    write_json(
        receipt,
        {
            "request": request,
            "request_sha256": request_digest(request),
            "suspension_request_sha256": history["request_sha256"],
        },
    )
    del state["suspension_reservation"]
    phases[phase].update(status="BUILDING", decision="PENDING")
    manifest.update(status="BUILDING", decision="PENDING")
    state["active_phase"] = phase
    state["blocked_phases"] = [item for item in state["blocked_phases"] if item != phase]
    state["current_phase"] = {
        "id": phase,
        "status": "BUILDING",
        "decision": "PENDING",
        "branch": manifest["branch"],
        "implementation_commit": manifest["implementation_commit"],
        "closure_commit": manifest["closure_commit"],
    }
    state["next_allowed_execution"] = next_allowed_execution(
        root, registry_list=registry["phases"], state=state
    )
    state["last_updated_at"] = iso_now()
    write_json(nxs / "project-state.json", state)
    write_json(nxs / "phase-registry.json", registry)
    write_json(nxs / f"phases/{phase}.json", manifest)
    acquire(root, phase, request["actor"])
    validate_invariants(root)


# No production CLI is registered. These internal entrypoints require a qualified
# process custody fence, and resume requires qualification of the fresh closure.
def suspend(root: Path, request: dict[str, Any], *, custody: CustodyFence) -> None:
    with custody(root, request):
        _suspend(root, request)


def resume(
    root: Path,
    request: dict[str, Any],
    *,
    custody: CustodyFence,
) -> None:
    with custody(root, request):
        _resume(root, request)
