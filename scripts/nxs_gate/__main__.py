from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from scripts.nxs_control import transaction as tx
from scripts.nxs_control.closure_evidence import require_candidate_tree
from scripts.nxs_control.core import ControlError, git, load_json, repository_root, write_json
from scripts.nxs_control.family_assessments import reconcile_families
from scripts.nxs_control.local_assessments import local_assessment_report
from scripts.nxs_control.regression_producer import collection_command, verify_regression
from scripts.nxs_control.test_results import summarize_reports
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

COMMANDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("repository_integrity", ("uv", "run", "python", "-m", "scripts.nxs_validate")),
    ("formatting", ("uv", "run", "ruff", "format", "--check", ".")),
    ("lint", ("uv", "run", "ruff", "check", ".")),
    ("typing", ("uv", "run", "mypy")),
    ("tests", ("uv", "run", "pytest", "-q")),
    ("sast", ("uv", "run", "bandit", "-q", "-lll", "-c", "pyproject.toml", "-r", "src", "scripts")),
    ("dependency_security", ("uv", "run", "pip-audit")),
)


#: the gate's own subprocess ceiling per command — NOT a test-suite budget. Raised
#: from 300s (audit corrective #10) after the P13 full-suite pytest run's organic,
#: legitimate growth across 10 correctives (1478 -> 1553 tests) pushed its own
#: wall-clock time into the 286-306s range on ordinary shared-machine load, making the
#: old ceiling a tooling false-positive rather than a real hang/deadlock signal.
#: Doesn't skip, weaken, or lower any check or threshold — every command below still
#: must exit 0 to pass; this only gives the slowest of them (tests) realistic room to
#: finish and report its actual result.
_COMMAND_TIMEOUT_SECONDS = 1800


def run_gate(root: Path, phase: str) -> dict[str, object]:
    # Hold the shared lease through execution and journal publication. The
    # subprocess inherits it, so supervisor exit does not release its lease.
    with repository_worker_lease(root):
        return _run_gate(root, phase)


def _run_gate(root: Path, phase: str) -> dict[str, object]:
    candidate = git(root, "rev-parse", "HEAD")
    directory = root / f".nxs/evidence/{phase}"
    with tx.fence(root, shared=True):
        require_candidate_tree(root, phase, candidate)
        before = {
            f".nxs/evidence/{phase}/{name}": tx._read(directory / name)
            for name in ("quality-gates.json", "tests.json")
        }
    runs = directory / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="gate-", dir=runs))
    xml = run / "pytest.xml"
    coverage = run / "coverage.json"
    family_capture = run / "test-family-capture.json"
    collection = run / "collection.json"
    mandatory = load_json(root / f".nxs/phases/{phase}.json")["mandatory_gates"]
    needs_regression = "regression" in mandatory
    collection_detail: dict[str, object] = {}
    if needs_regression:
        command = collection_command(collection)
        completed = run_worker_command(root, command, timeout=_COMMAND_TIMEOUT_SECONDS)
        collection_logs = {}
        for stream in ("stdout", "stderr"):
            path = run / f"collection.{stream}.log"
            data = getattr(completed, stream).encode("utf-8")
            path.write_bytes(data)
            collection_logs[stream] = {
                "path": str(path.relative_to(directory)),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        collection_detail = {
            "command": list(command),
            "exit_code": completed.returncode,
            "logs": collection_logs,
        }
    test_summary: dict[str, object] = {
        "phase": phase,
        "implementation_commit": candidate,
        "result": "FAIL",
        "artifacts": [str(xml.relative_to(directory)), str(coverage.relative_to(directory))],
    }
    gates: dict[str, str] = {}
    details: dict[str, dict[str, object]] = {}
    for name, command in COMMANDS:
        if name == "tests":
            command = (
                *command,
                "-p",
                "scripts.nxs_control.pytest_family_capture",
                f"--nxs-family-report={family_capture}",
                f"--junitxml={xml}",
                f"--cov-report=json:{coverage}",
            )
        completed = run_worker_command(root, command, timeout=_COMMAND_TIMEOUT_SECONDS)
        log_receipts = {}
        for stream in ("stdout", "stderr"):
            path = run / f"{name}.{stream}.log"
            data = getattr(completed, stream).encode("utf-8")
            path.write_bytes(data)
            log_receipts[stream] = {
                "path": str(path.relative_to(directory)),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        gates[name] = "PASS" if completed.returncode == 0 else "FAIL"
        if name == "tests":
            test_summary["exit_code"] = completed.returncode
            try:
                summary = summarize_reports(xml, coverage)
                test_summary.update(summary)
                if (
                    completed.returncode == 0
                    and summary["passed"] > 0
                    and all(summary[k] == 0 for k in ("failed", "errors", "skipped"))
                    and summary["coverage_percent"] >= 90
                ):
                    test_summary["result"] = "PASS"
                else:
                    gates[name] = "FAIL"
            except ControlError as exc:
                test_summary["report_error"] = str(exc)
                gates[name] = "FAIL"
        details[name] = {
            "command": list(command),
            "exit_code": completed.returncode,
            "output_tail": (completed.stdout + completed.stderr)[-2000:],
            "logs": log_receipts,
        }
    try:
        if not family_capture.is_file() or not xml.is_file():
            raise ControlError("required family capture or JUnit report missing")
        families = reconcile_families(family_capture, xml)
    except (ControlError, OSError, ValueError) as exc:
        families = {"result": "BLOCK", "reason": str(exc), "certification_claim": False}
    if families["result"] != "PASS":
        gates["tests"] = "FAIL"
        test_summary["result"] = "FAIL"
        test_summary["family_reconciliation_error"] = families.get(
            "reason", "family capture failed"
        )
    write_json(
        run / "test-family-assessments.json",
        {
            **families,
            "phase": phase,
            "implementation_commit": candidate,
            "scope": "TEST_FAMILY_EXECUTION_NOT_CLOSURE",
        },
    )
    if needs_regression:
        try:
            if collection_detail["exit_code"] != 0:
                raise ControlError("regression collection command failed")
            regression = verify_regression(collection, family_capture, xml, coverage)
        except (ControlError, OSError, ValueError) as exc:
            regression = {"result": "FAIL", "reason": str(exc), "certification_claim": False}
            gates["tests"] = "FAIL"
            test_summary["result"] = "FAIL"
        write_json(
            run / "regression-verification.json",
            {
                **regression,
                "phase": phase,
                "implementation_commit": candidate,
                "collection_command": collection_detail,
            },
        )
    from scripts.nxs_control.governance_prerequisites import (
        GATE_GROUPS,
        RECEIPT,
        build_receipt,
    )

    if set(mandatory) & GATE_GROUPS.keys():
        try:
            governance = build_receipt(directory, str(run.relative_to(directory)), phase, candidate)
        except (ControlError, OSError, ValueError) as exc:
            governance = {
                "phase": phase,
                "implementation_commit": candidate,
                "result": "FAIL",
                "reason": str(exc),
                "certification_claim": False,
            }
            gates["tests"] = "FAIL"
            test_summary["result"] = "FAIL"
        write_json(run / RECEIPT, governance)
    require_candidate_tree(root, phase, candidate)
    result = "PASS" if all(value == "PASS" for value in gates.values()) else "FAIL"
    evidence: dict[str, object] = {
        "schema_version": "1.0.0",
        "phase": phase,
        "implementation_commit": candidate,
        "result": result,
        "decision_eligibility": "GO" if result == "PASS" else "NO_GO",
        "executed_at": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "gates": gates,
        "details": details,
    }
    # Publish the two pointers in one recoverable transaction, without holding a
    # writer lock while pytest subprocesses execute their own validation.
    with tx.fence(root) as journal:
        require_candidate_tree(root, phase, candidate)
        after = {}
        for filename, value in (("quality-gates.json", evidence), ("tests.json", test_summary)):
            name = f".nxs/evidence/{phase}/{filename}"
            path = directory / filename
            if tx._read(path) != before[name]:
                raise ControlError("gate evidence changed during execution")
            if before[name] is not None:
                shutil.copy2(path, run / f"previous-{filename}")
            write_json(run / filename, value)
            after[name] = tx._encode(value)
        manifest = load_json(root / f".nxs/phases/{phase}.json")
        write_json(
            run / "local-assessments.json",
            local_assessment_report(
                phase,
                candidate,
                manifest["mandatory_gates"],
                evidence,
                test_summary,
                str(run.relative_to(directory)),
            ),
        )
        tx.publish_locked(root, journal, before, after, expected_head=candidate)
    return evidence


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", required=True)
    arguments = parser.parse_args()
    evidence = run_gate(repository_root(), arguments.phase)
    print("NXS QUALITY GATE")
    print(f"RESULT: {evidence['result']}")
    print(f"GO/NO-GO ELIGIBILITY: {evidence['decision_eligibility']}")
    return 0 if evidence["result"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
