"""Partial machine-produced assessments; never an authorization or full matrix."""

from __future__ import annotations

from typing import Any

from scripts.nxs_control.core import ControlError

DIRECT = frozenset(
    {
        "repository_integrity",
        "formatting",
        "lint",
        "typing",
        "sast",
        "dependency_security",
    }
)


def local_assessment_report(
    phase: str,
    candidate: str,
    mandatory: list[str],
    gates: dict[str, Any],
    tests: dict[str, Any],
    run_prefix: str,
) -> dict[str, Any]:
    """Derive only locally demonstrated controls from one gate execution.

    A full suite alone is not evidence for every test family or operational gate.
    This report is partial, not a gate-assessments.json authorization input.
    """
    for doc in (gates, tests):
        if doc.get("phase") != phase or doc.get("implementation_commit") != candidate:
            raise ControlError("local assessment candidate mismatch")
    if not mandatory or len(mandatory) != len(set(mandatory)):
        raise ControlError("invalid local assessment manifest")
    entries: dict[str, dict[str, Any]] = {}
    for name in mandatory:
        if name in DIRECT:
            outcome = gates["gates"].get(name)
            detail = gates["details"].get(name, {})
            result = (
                "PASS"
                if outcome == "PASS"
                and type(detail.get("exit_code")) is int
                and detail["exit_code"] == 0
                else "FAIL"
            )
            entries[name] = {
                "result": result,
                "evidence_sources": [f"{run_prefix}/quality-gates.json#details.{name}"],
            }
        elif name == "coverage":
            percent = tests.get("coverage_percent")
            passed = tests.get("passed")
            valid = (
                tests.get("result") == "PASS"
                and gates["gates"].get("tests") == "PASS"
                and type(passed) is int
                and passed > 0
                and all(
                    type(tests.get(k)) is int and tests[k] == 0
                    for k in ("failed", "errors", "skipped", "exit_code")
                )
                and not isinstance(percent, bool)
                and isinstance(percent, (int, float))
                and 90 <= percent <= 100
            )
            entries[name] = {
                "result": "PASS" if valid else "FAIL",
                "evidence_sources": [f"{run_prefix}/tests.json"],
            }
        else:
            entries[name] = {"result": "PENDING", "evidence_sources": []}
    return {
        "phase": phase,
        "implementation_commit": candidate,
        "scope": "LOCAL_PARTIAL_NOT_CLOSURE",
        "certification_claim": False,
        "assessments": entries,
        "pass_count": sum(item["result"] == "PASS" for item in entries.values()),
        "fail_count": sum(item["result"] == "FAIL" for item in entries.values()),
        "pending_count": sum(item["result"] == "PENDING" for item in entries.values()),
    }
