"""Synthetic receipt consistency tests; no external authority is fabricated."""

import hashlib

import pytest

from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.family_assessments import FAMILIES, reconcile_families
from scripts.nxs_control.producer_binding import verify_local_producer
from scripts.nxs_gate.__main__ import COMMANDS

SHA = "a" * 40
PHASE = "NXS-P22"


@pytest.fixture
def receipt(tmp_path):
    prefix = "runs/gate-fixture"
    run = tmp_path / prefix
    run.mkdir(parents=True)
    nodes = [f"{path}test_fixture.py::test_case" for path in FAMILIES.values()]
    xml = run / "pytest.xml"
    xml.write_text(
        '<testsuite tests="6" failures="0" errors="0" skipped="0">'
        + "".join(
            f'<testcase classname="{classname}" name="test_case"/>'
            for classname in [
                node.split("::")[0].removesuffix(".py").replace("/", ".") for node in nodes
            ]
        )
        + "</testsuite>"
    )
    write_json(
        run / "coverage.json",
        {
            "meta": {"branch_coverage": True},
            "totals": {
                "covered_lines": 90,
                "num_statements": 99,
                "covered_branches": 1,
                "num_branches": 1,
                "percent_covered": 91.0,
            },
        },
    )
    capture = run / "test-family-capture.json"
    write_json(
        capture,
        {
            "collected": nodes,
            "deselected": [],
            "collection_errors": [],
            "exit_code": 0,
            "reports": [
                {"nodeid": node, "when": stage, "outcome": "passed", "xfail": False}
                for node in nodes
                for stage in ("setup", "call", "teardown")
            ],
        },
    )
    base = {"phase": PHASE, "implementation_commit": SHA}
    write_json(
        run / "test-family-assessments.json",
        {**reconcile_families(capture, xml), **base, "scope": "TEST_FAMILY_EXECUTION_NOT_CLOSURE"},
    )
    details = {}
    for name, command in COMMANDS:
        if name == "tests":
            command = (
                *command,
                "-p",
                "scripts.nxs_control.pytest_family_capture",
                f"--nxs-family-report={capture}",
                f"--junitxml={xml}",
                f"--cov-report=json:{run / 'coverage.json'}",
            )
        logs = {}
        for stream in ("stdout", "stderr"):
            p = run / f"{name}.{stream}.log"
            p.write_text("synthetic")
            logs[stream] = {
                "path": str(p.relative_to(tmp_path)),
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            }
        details[name] = {"command": list(command), "exit_code": 0, "logs": logs}
    gates = {**base, "result": "PASS", "gates": dict.fromkeys(details, "PASS"), "details": details}
    tests = {
        **base,
        "result": "PASS",
        "exit_code": 0,
        "passed": 6,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
        "coverage_percent": 91.0,
        "artifacts": [f"{prefix}/pytest.xml", f"{prefix}/coverage.json"],
    }
    for name, value in (("quality-gates.json", gates), ("tests.json", tests)):
        write_json(tmp_path / name, value)
        write_json(run / name, value)
    return tmp_path, run


def test_complete_local_receipt(receipt):
    root, _ = receipt
    assert len(verify_local_producer(root, PHASE, SHA)) == 22


@pytest.mark.parametrize(
    "kind",
    [
        "tamper",
        "missing",
        "foreign_log",
        "wrong_command",
        "wrong_test_command",
        "stale_pointer",
        "bad_family",
        "mixed_raw",
        "stale_sha",
    ],
)
def test_reject_inconsistent_receipt(receipt, kind):
    root, run = receipt
    gates = load_json(root / "quality-gates.json")
    tests = load_json(root / "tests.json")
    if kind == "tamper":
        (run / "lint.stdout.log").write_text("changed")
    elif kind == "missing":
        (run / "lint.stderr.log").unlink()
    elif kind == "foreign_log":
        gates["details"]["lint"]["logs"]["stdout"]["path"] = "other.log"
    elif kind == "wrong_command":
        gates["details"]["lint"]["command"] = ["true"]
    elif kind == "wrong_test_command":
        gates["details"]["tests"]["command"].append("-k")
    elif kind == "stale_pointer":
        write_json(run / "tests.json", {})
    elif kind == "bad_family":
        p = run / "test-family-assessments.json"
        value = load_json(p)
        value["families"]["security_tests"]["passed"] = 0
        write_json(p, value)
    elif kind == "mixed_raw":
        tests["artifacts"][1] = "runs/gate-other/coverage.json"
    for name, value in (("quality-gates.json", gates), ("tests.json", tests)):
        write_json(root / name, value)
        if kind != "stale_pointer":
            write_json(run / name, value)
    with pytest.raises(ControlError):
        verify_local_producer(root, PHASE, "b" * 40 if kind == "stale_sha" else SHA)
