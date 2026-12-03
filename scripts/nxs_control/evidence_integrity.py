"""Candidate-bound evidence integrity; hashes are not a substitute for review."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, load_json
from scripts.nxs_control.test_results import summarize_reports

RECEIPT = "closure-evidence-digests.json"
REQUIRED = {
    "gate-assessments.json",
    "quality-gates.json",
    "quality-matrix.json",
    "tests.json",
    "github-exact-head.json",
}


def _file(directory: Path, name: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", name):
        raise ControlError("unsafe evidence path")
    parts = name.split("/")
    if any(part in {".", ".."} for part in parts) or name == RECEIPT:
        raise ControlError("unsafe or recursive evidence path")
    path = directory / name
    if any(p.is_symlink() for p in (path, *path.parents) if p != directory.parent):
        raise ControlError("symlink evidence path")
    if not path.is_file():
        raise ControlError("evidence file missing")
    return path


def _fragment(path: Path, fragment: str) -> None:
    if not fragment or not re.fullmatch(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*", fragment):
        raise ControlError("invalid evidence fragment")
    value: Any = load_json(path)
    for key in fragment.split("."):
        if not isinstance(value, dict) or key not in value:
            raise ControlError("evidence fragment missing")
        value = value[key]


def assemble_matrix(
    phase: str,
    candidate: str,
    mandatory: list[str],
    assessment: dict[str, Any],
) -> dict[str, Any]:
    """Assemble explicit assessments; do not infer PASS from unrelated commands."""
    if assessment.get("phase") != phase or assessment.get("implementation_commit") != candidate:
        raise ControlError("gate assessment identity mismatch")
    entries = assessment.get("assessments")
    if not isinstance(entries, dict) or not mandatory or set(entries) != set(mandatory):
        raise ControlError("gate assessments must exactly cover mandatory controls")
    sources: dict[str, list[str]] = {}
    for gate, item in entries.items():
        if not isinstance(item, dict) or item.get("result") != "PASS":
            raise ControlError("mandatory gate assessment missing or not PASS")
        refs = item.get("evidence_sources")
        if (
            not isinstance(refs, list)
            or not refs
            or any(
                not isinstance(ref, str)
                or ref.partition("#")[0]
                in {"gate-assessments.json", "quality-matrix.json", RECEIPT}
                for ref in refs
            )
        ):
            raise ControlError("gate assessment requires non-circular evidence sources")
        sources[gate] = [*refs, f"gate-assessments.json#assessments.{gate}"]
    return {
        "schema_version": "1.0.0",
        "phase": phase,
        "implementation_commit": candidate,
        "result": "PASS",
        "mandatory_gate_count": len(mandatory),
        "missing_mandatory_gates": [],
        "gates": dict.fromkeys(mandatory, "PASS"),
        "evidence_sources": sources,
    }


def collect_digests(
    directory: Path,
    phase: str,
    candidate: str,
    *,
    matrix_override: dict[str, Any] | None = None,
) -> dict[str, str]:
    matrix = (
        matrix_override
        if matrix_override is not None
        else load_json(_file(directory, "quality-matrix.json"))
    )
    assessment = load_json(_file(directory, "gate-assessments.json"))
    expected = assemble_matrix(phase, candidate, list(matrix.get("gates", {})), assessment)
    if matrix != expected:
        raise ControlError("matrix disagrees with explicit gate assessments")
    gates = matrix.get("gates")
    sources = matrix.get("evidence_sources")
    if not isinstance(gates, dict) or not isinstance(sources, dict) or set(sources) != set(gates):
        raise ControlError("matrix evidence source coverage incomplete")
    names = set(REQUIRED)
    for refs in sources.values():
        if not isinstance(refs, list) or not refs or any(not isinstance(ref, str) for ref in refs):
            raise ControlError("mandatory gate has no evidence source")
        for ref in refs:
            name, sep, fragment = ref.partition("#")
            if name == "quality-matrix.json":
                raise ControlError("matrix cannot serve as its own evidence")
            path = _file(directory, name)
            if sep:
                _fragment(path, fragment)
            names.add(name)
    tests = load_json(_file(directory, "tests.json"))
    artifacts = tests.get("artifacts")
    if (
        not isinstance(artifacts, list)
        or len(artifacts) != 2
        or any(not isinstance(x, str) for x in artifacts)
    ):
        raise ControlError("raw test evidence missing")
    if (
        len(set(artifacts)) != 2
        or not any(x.endswith(".xml") for x in artifacts)
        or not any(x.endswith(".json") for x in artifacts)
    ):
        raise ControlError("raw test evidence invalid")
    names.update(artifacts)
    xml = next(x for x in artifacts if x.endswith(".xml"))
    coverage = next(x for x in artifacts if x.endswith(".json"))
    summary = summarize_reports(_file(directory, xml), _file(directory, coverage))
    if any(tests.get(key) != value for key, value in summary.items()):
        raise ControlError("test evidence disagrees with raw reports")
    for name in names - {"quality-matrix.json", "github-exact-head.json"} - set(artifacts):
        if name.endswith(".json"):
            doc = load_json(_file(directory, name))
            if doc.get("phase") != phase or doc.get("implementation_commit") != candidate:
                raise ControlError("evidence source not bound to phase and candidate")
    from scripts.nxs_control.producer_binding import local_gate_sources, verify_local_producer

    producer_digests = verify_local_producer(directory, phase, candidate)
    prefix = xml.removesuffix("/pytest.xml")
    for gate, ref in local_gate_sources(prefix).items():
        if gate in gates and ref not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"local gate source mismatch: {gate}")
    from scripts.nxs_control.operational_producers import COMMANDS
    from scripts.nxs_control.operational_producers import RECEIPT as OPS_RECEIPT
    from scripts.nxs_control.operational_producers import verify as verify_operational

    operational_digests = verify_operational(directory, phase, candidate, set(gates))
    for gate in set(gates) & COMMANDS.keys():
        ref = f"{OPS_RECEIPT}#assessments.{gate}"
        if ref not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"operational gate source mismatch: {gate}")
    producer_digests.update(operational_digests)
    from scripts.nxs_control.secret_producer import RECEIPT as SECRET_RECEIPT
    from scripts.nxs_control.secret_producer import verify as verify_secret

    if "secret_scan" in gates:
        if SECRET_RECEIPT not in assessment["assessments"]["secret_scan"]["evidence_sources"]:
            raise ControlError("secret scan source mismatch")
        producer_digests.update(verify_secret(directory, phase, candidate))
    from scripts.nxs_control.regression_producer import verify_archived_regression

    if "regression" in gates:
        ref = f"{prefix}/regression-verification.json"
        if ref not in assessment["assessments"]["regression"]["evidence_sources"]:
            raise ControlError("regression gate source mismatch")
        producer_digests.update(verify_archived_regression(directory, prefix, phase, candidate))
    from scripts.nxs_control.container_producer import GATES as CONTAINER_GATES
    from scripts.nxs_control.container_producer import MULTIARCH_RECEIPT, verify_multiarch

    for gate in set(gates) & CONTAINER_GATES:
        if MULTIARCH_RECEIPT not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"container gate source mismatch: {gate}")
    if set(gates) & CONTAINER_GATES:
        producer_digests.update(verify_multiarch(directory, phase, candidate))
    from scripts.nxs_control.runtime_producer import GATES as RUNTIME_GATES
    from scripts.nxs_control.runtime_producer import RECEIPT as RUNTIME_RECEIPT
    from scripts.nxs_control.runtime_producer import verify_multiarch_runtime

    for gate in set(gates) & RUNTIME_GATES:
        if RUNTIME_RECEIPT not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"runtime gate source mismatch: {gate}")
    if set(gates) & RUNTIME_GATES:
        producer_digests.update(verify_multiarch_runtime(directory, phase, candidate))
    from scripts.nxs_control.governance_prerequisites import (
        governance_sources,
        verify_archived_governance,
    )

    governance_refs = governance_sources(prefix)
    for gate in set(gates) & governance_refs.keys():
        if governance_refs[gate] not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"governance prerequisite source mismatch: {gate}")
    if set(gates) & governance_refs.keys():
        governance_digests = verify_archived_governance(directory, prefix, phase, candidate)
        if any(
            name in producer_digests and producer_digests[name] != digest
            for name, digest in governance_digests.items()
        ):
            raise ControlError("governance artifacts differ from verified producer evidence")
        producer_digests.update(governance_digests)
    from scripts.nxs_control.clean_room_producer import RECEIPT as CLEAN_RECEIPT
    from scripts.nxs_control.clean_room_producer import verify as verify_clean
    from scripts.nxs_control.github_ci_producer import RECEIPT as CI_RECEIPT
    from scripts.nxs_control.github_ci_producer import verify as verify_ci

    for gate, ref in (("clean_room", CLEAN_RECEIPT), ("github_ci", CI_RECEIPT)):
        if gate in gates and ref not in assessment["assessments"][gate]["evidence_sources"]:
            raise ControlError(f"external gate source mismatch: {gate}")
    if "clean_room" in gates:
        producer_digests.update(verify_clean(directory, phase, candidate, prefix))
    if "github_ci" in gates:
        producer_digests.update(verify_ci(directory, phase, candidate))
    names.update(producer_digests)
    digests = {
        name: hashlib.sha256(_file(directory, name).read_bytes()).hexdigest()
        for name in sorted(names)
        if name != "quality-matrix.json" or matrix_override is None
    }
    if any(digests.get(name) != digest for name, digest in producer_digests.items()):
        raise ControlError("local producer evidence changed during sealing")
    if matrix_override is not None:
        raw = (json.dumps(matrix_override, indent=2, sort_keys=True) + "\n").encode("utf-8")
        digests["quality-matrix.json"] = hashlib.sha256(raw).hexdigest()
    return digests


def seal(
    directory: Path, phase: str, candidate: str, *, matrix_override: dict[str, Any] | None = None
) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "phase": phase,
        "implementation_commit": candidate,
        "sha256": collect_digests(directory, phase, candidate, matrix_override=matrix_override),
    }


def require_evidence_integrity(directory: Path, phase: str, candidate: str) -> None:
    path = directory / RECEIPT
    if path.is_symlink() or not path.is_file():
        raise ControlError("closure evidence digest receipt missing")
    if load_json(path) != seal(directory, phase, candidate):
        raise ControlError("closure evidence digest receipt mismatch")
