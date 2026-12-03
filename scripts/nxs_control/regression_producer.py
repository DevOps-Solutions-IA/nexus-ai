"""Reconcile separately collected test identities with the complete regression.

Local evidence consistency only; never grants independent executor authority.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, load_json
from scripts.nxs_control.family_assessments import FAMILIES, reconcile_families
from scripts.nxs_control.test_results import summarize_reports


def verify_regression(collection: Path, capture: Path, xml: Path, coverage: Path) -> dict[str, Any]:
    """Require an exact ordered, nonempty collection and a complete successful run."""
    files = (collection, capture, xml, coverage)
    if any(p.is_symlink() or not p.is_file() for p in files):
        raise ControlError("missing or unsafe regression artifacts")
    if len({p.resolve() for p in files}) != len(files):
        raise ControlError("regression artifacts must be distinct")
    before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]
    independent = load_json(collection)
    executed = load_json(capture)
    nodes = independent.get("collected")
    if (
        type(independent.get("exit_code")) is not int
        or independent["exit_code"] != 0
        or independent.get("deselected") != []
        or independent.get("collection_errors") != []
        or independent.get("reports") != []
        or not isinstance(nodes, list)
        or not nodes
        or any(not isinstance(node, str) for node in nodes)
        or len(set(nodes)) != len(nodes)
        or nodes != executed.get("collected")
    ):
        raise ControlError("separate collection differs from executed regression")
    families = reconcile_families(capture, xml)
    summary = summarize_reports(xml, coverage)
    if (
        families["result"] != "PASS"
        or any(families["families"][name]["result"] != "PASS" for name in FAMILIES)
        or summary["passed"] != len(nodes)
        or any(summary[k] != 0 for k in ("failed", "errors", "skipped"))
        or summary["coverage_percent"] < 90
    ):
        raise ControlError("regression quality requirements not satisfied")
    if before != [hashlib.sha256(p.read_bytes()).hexdigest() for p in files]:
        raise ControlError("regression artifacts changed during verification")
    return {
        "scope": "REGRESSION_CONSISTENCY_NOT_INDEPENDENT_AUTHORITY",
        "certification_claim": False,
        "result": "PASS",
        "collection_count": len(nodes),
        "families": families["families"],
        "summary": summary,
        "sha256": dict(zip(("collection", "capture", "xml", "coverage"), before, strict=True)),
    }


COLLECTION_COMMAND = (
    "uv",
    "run",
    "pytest",
    "-q",
    "--collect-only",
    "--no-cov",
    "-p",
    "scripts.nxs_control.pytest_family_capture",
)


def collection_command(collection: Path) -> tuple[str, ...]:
    return (*COLLECTION_COMMAND, f"--nxs-family-report={collection}")


def verify_archived_regression(
    directory: Path, prefix: str, phase: str, candidate: str
) -> dict[str, str]:
    """Bind the precollection and raw regression to the same archived producer run."""
    from scripts.nxs_control.evidence_integrity import _file

    ref = f"{prefix}/regression-verification.json"
    collection = f"{prefix}/collection.json"
    capture = f"{prefix}/test-family-capture.json"
    xml = f"{prefix}/pytest.xml"
    coverage = f"{prefix}/coverage.json"
    receipt = load_json(_file(directory, ref))
    detail = receipt.get("collection_command")
    if (
        not isinstance(detail, dict)
        or type(detail.get("exit_code")) is not int
        or detail["exit_code"] != 0
    ):
        raise ControlError("regression collection command failed")
    command = detail.get("command")
    if (
        not isinstance(command, list)
        or command[:-1] != list(COLLECTION_COMMAND)
        or not isinstance(command[-1], str)
        or not command[-1].startswith("--nxs-family-report=")
        or not command[-1].removeprefix("--nxs-family-report=").endswith(f"/{collection}")
    ):
        raise ControlError("regression collection command mismatch")
    logs = detail.get("logs")
    if not isinstance(logs, dict) or set(logs) != {"stdout", "stderr"}:
        raise ControlError("regression collection logs missing")
    names = [ref, collection, capture, xml, coverage]
    for stream in ("stdout", "stderr"):
        name = f"{prefix}/collection.{stream}.log"
        digest = hashlib.sha256(_file(directory, name).read_bytes()).hexdigest()
        if logs[stream] != {"path": name, "sha256": digest}:
            raise ControlError("regression collection log mismatch")
        names.append(name)
    result = verify_regression(
        *(_file(directory, name) for name in (collection, capture, xml, coverage))
    )
    if receipt != {
        **result,
        "phase": phase,
        "implementation_commit": candidate,
        "collection_command": detail,
    }:
        raise ControlError("regression receipt disagrees with raw artifacts")
    return {name: hashlib.sha256(_file(directory, name).read_bytes()).hexdigest() for name in names}
