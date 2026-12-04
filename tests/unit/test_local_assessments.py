from __future__ import annotations

import pytest

from scripts.nxs_control.core import ControlError
from scripts.nxs_control.local_assessments import DIRECT, local_assessment_report

PHASE = "NXS-P21"
SHA = "a" * 40
MANDATORY = [*sorted(DIRECT), "coverage", "integration_tests", "security_tests", "github_ci"]


def reports():
    base = {"phase": PHASE, "implementation_commit": SHA}
    gates = {
        **base,
        "gates": dict.fromkeys([*DIRECT, "tests"], "PASS"),
        "details": {key: {"exit_code": 0} for key in DIRECT},
    }
    tests = {
        **base,
        "result": "PASS",
        "passed": 3029,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "exit_code": 0,
        "coverage_percent": 91.4,
    }
    return gates, tests


def test_only_direct_proofs_are_assessed():
    gates, tests = reports()
    result = local_assessment_report(PHASE, SHA, MANDATORY, gates, tests, "runs/fixture")
    assert result["pass_count"] == 7
    assert result["pending_count"] == 3
    assert result["certification_claim"] is False
    assert result["assessments"]["github_ci"]["result"] == "PENDING"


def test_failing_report_does_not_promote_coverage():
    gates, tests = reports()
    tests.update(result="FAIL", failed=54, exit_code=1, coverage_percent=91.12)
    result = local_assessment_report(PHASE, SHA, MANDATORY, gates, tests, "runs/fixture")
    assert result["assessments"]["coverage"]["result"] == "FAIL"
    assert result["pass_count"] == 6


def test_mismatched_candidate_rejected():
    gates, tests = reports()
    tests["implementation_commit"] = "b" * 40
    with pytest.raises(ControlError, match="candidate mismatch"):
        local_assessment_report(PHASE, SHA, MANDATORY, gates, tests, "runs/fixture")


def test_failed_local_exit_cannot_be_overridden_by_label():
    gates, tests = reports()
    gates["details"]["lint"]["exit_code"] = 1
    result = local_assessment_report(PHASE, SHA, MANDATORY, gates, tests, "runs/fixture")
    assert result["assessments"]["lint"]["result"] == "FAIL"
