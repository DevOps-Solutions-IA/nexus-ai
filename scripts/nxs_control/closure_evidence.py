"""Local candidate evidence validation. External review remains a separate gate."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json

LOCAL_GATES = frozenset(
    {
        "repository_integrity",
        "formatting",
        "lint",
        "typing",
        "tests",
        "sast",
        "dependency_security",
    }
)


def require_local_evidence(
    phase: str,
    candidate: str,
    mandatory: list[str],
    gates: dict[str, Any],
    matrix: dict[str, Any],
    tests: dict[str, Any],
) -> None:
    for label, doc in (("quality gates", gates), ("matrix", matrix), ("tests", tests)):
        if doc.get("phase") != phase or doc.get("implementation_commit") != candidate:
            raise ControlError(f"{label}: phase or implementation commit mismatch")
        if doc.get("result") != "PASS":
            raise ControlError(f"{label}: result is not PASS")
    if gates.get("gates") != dict.fromkeys(LOCAL_GATES, "PASS"):
        raise ControlError("local gate set incomplete or failing")
    details = gates.get("details")
    if (
        not isinstance(details, dict)
        or set(details) != LOCAL_GATES
        or any(
            not isinstance(item, dict)
            or type(item.get("exit_code")) is not int
            or item["exit_code"] != 0
            for item in details.values()
        )
    ):
        raise ControlError("local command exit evidence incomplete or failing")
    if not mandatory or len(mandatory) != len(set(mandatory)):
        raise ControlError("invalid mandatory gate set")
    if matrix.get("gates") != dict.fromkeys(mandatory, "PASS"):
        raise ControlError("mandatory gate set incomplete or failing")
    if (
        matrix.get("mandatory_gate_count") != len(mandatory)
        or matrix.get("missing_mandatory_gates") != []
    ):
        raise ControlError("mandatory matrix metadata inconsistent")
    if any(
        type(tests.get(key)) is not int or tests[key] != 0
        for key in ("failed", "errors", "skipped", "exit_code")
    ):
        raise ControlError("tests have failing or missing outcomes")
    if type(tests.get("passed")) is not int or tests["passed"] <= 0:
        raise ControlError("missing successful tests")
    coverage = tests.get("coverage_percent")
    if (
        isinstance(coverage, bool)
        or not isinstance(coverage, (float, int))
        or not 90 <= coverage <= 100
    ):
        raise ControlError("coverage evidence below threshold or invalid")


def require_candidate_tree(root: Path, phase: str, candidate: str) -> None:
    """Stage B may alter only the selected phase's evidence and transition documents."""
    if not re.fullmatch(r"NXS-P[0-9]{2}", phase) or not re.fullmatch(r"[0-9a-f]{40}", candidate):
        raise ControlError("invalid phase or candidate identity")
    if git(root, "rev-parse", "HEAD") != candidate:
        raise ControlError("candidate is not current HEAD")
    allowed = {
        ".nxs/project-state.json",
        ".nxs/phase-registry.json",
        ".nxs/execution-lock.json",
        f".nxs/phases/{phase}.json",
    }
    prefix = f".nxs/evidence/{phase}/"
    paths = set(git(root, "diff", "--name-only", "--no-renames", candidate, "--").splitlines())
    paths.update(
        git(root, "diff", "--cached", "--name-only", "--no-renames", candidate, "--").splitlines()
    )
    paths.update(git(root, "ls-files", "--others", "--exclude-standard").splitlines())
    if any(path not in allowed and not path.startswith(prefix) for path in paths):
        raise ControlError("candidate source drift outside Stage B scope")
    require_stage_b_semantics(root, phase, candidate)


def require_stage_b_semantics(root: Path, phase: str, candidate: str) -> None:
    """Only the deterministic BUILDING -> VALIDATING transition may be uncommitted."""

    def committed(relative: str) -> dict[str, Any]:
        value = json.loads(git(root, "show", f"{candidate}:{relative}"))
        if not isinstance(value, dict):
            raise ControlError("invalid committed Stage B document")
        return value

    manifest_path = f".nxs/phases/{phase}.json"
    manifest = committed(manifest_path)
    registry_path = ".nxs/phase-registry.json"
    registry = committed(registry_path)
    state_path = ".nxs/project-state.json"
    state = committed(state_path)
    actual_manifest = load_json(root / manifest_path)
    actual_state = load_json(root / state_path)
    if manifest["status"] == "BUILDING" and actual_manifest["status"] == "VALIDATING":
        if state["active_phase"] != phase or state["current_phase"]["id"] != phase:
            raise ControlError("Stage B phase is not active/current in candidate")
        manifest.update(status="VALIDATING", decision="PENDING")
        matches = [p for p in registry["phases"] if p["id"] == phase]
        if len(matches) != 1 or matches[0]["status"] != "BUILDING":
            raise ControlError("invalid committed Stage B registry")
        matches[0].update(status="VALIDATING", decision="PENDING")
        state["current_phase"].update(status="VALIDATING", decision="PENDING")
        state["last_updated_at"] = actual_state["last_updated_at"]
    if (
        actual_manifest != manifest
        or load_json(root / registry_path) != registry
        or actual_state != state
        or load_json(root / ".nxs/execution-lock.json") != committed(".nxs/execution-lock.json")
    ):
        raise ControlError("Stage B state delta is not the authorized transition")
