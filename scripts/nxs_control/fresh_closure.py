"""Revalidate a completed corrective phase before consuming a suspension reservation."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.closure_authority import require_github_authority
from scripts.nxs_control.closure_evidence import require_local_evidence
from scripts.nxs_control.core import ControlError, git, indexed, load_json
from scripts.nxs_control.evidence_integrity import RECEIPT, require_evidence_integrity


def require_fresh_closure(root: Path, phase: str, previous: dict[str, Any]) -> None:
    nxs = root / ".nxs"
    manifest_path = f".nxs/phases/{phase}.json"
    manifest = load_json(root / manifest_path)
    candidate = manifest.get("implementation_commit")
    if (
        manifest["status"] != "READY"
        or manifest["decision"] != "GO"
        or not isinstance(candidate, str)
        or not re.fullmatch(r"[a-f0-9]{40}", candidate)
        or candidate == previous.get("implementation_commit")
        or git(root, "merge-base", candidate, "HEAD") != candidate
    ):
        raise ControlError("fresh corrective closure identity invalid")
    tested_manifest = json.loads(git(root, "show", f"{candidate}:{manifest_path}"))
    for key in ("mandatory_gates", "requirements_implemented", "branch", "dependencies"):
        if manifest[key] != tested_manifest[key]:
            raise ControlError("corrective closure contract differs from tested candidate")
    directory = nxs / "evidence" / phase
    gates = load_json(directory / "quality-gates.json")
    matrix = load_json(directory / "quality-matrix.json")
    tests = load_json(directory / "tests.json")
    require_local_evidence(phase, candidate, manifest["mandatory_gates"], gates, matrix, tests)
    require_evidence_integrity(directory, phase, candidate)
    digest_record = load_json(directory / RECEIPT)
    # Resume requires committed closure artifacts; ignored or untracked evidence
    # cannot silently acquire authority through a locally recomputed digest.
    for filename in [RECEIPT, *digest_record["sha256"]]:
        git(
            root, "ls-files", "--error-unmatch", "--", str((directory / filename).relative_to(root))
        )
    readiness = [
        entry for entry in load_json(nxs / "readiness.json")["phases"] if entry["phase"] == phase
    ]
    if len(readiness) != 1:
        raise ControlError("missing unique corrective readiness record")
    record = readiness[0]
    if any(
        record.get(key) != value
        for key, value in {
            "implementation_commit": candidate,
            "branch": manifest["branch"],
            "status": "READY",
            "decision": "GO",
            "gates": matrix["gates"],
            "requirements": manifest["requirements_implemented"],
            "test_count": tests["passed"],
            "security_status": "PASS",
            "regression_status": "PASS",
        }.items()
    ):
        raise ControlError("corrective readiness record disagrees with evidence")
    requirements = indexed(load_json(nxs / "requirements.json")["requirements"], "requirement")
    for identifier in manifest["requirements_implemented"]:
        if requirements[identifier]["status"] != "VALIDATED":
            raise ControlError("corrective requirement not validated")
    require_github_authority(root, phase, candidate)
