"""Synthetic negative fixtures; no operational authority is fabricated."""

import json

import pytest

from scripts.nxs_control.core import ControlError
from scripts.nxs_control.family_assessments import FAMILIES
from scripts.nxs_control.regression_producer import verify_regression


@pytest.fixture
def reports(tmp_path):
    nodes = [f"{prefix}test_example.py::test_case" for prefix in FAMILIES.values()]
    collection = tmp_path / "collection.json"
    capture = tmp_path / "capture.json"
    xml = tmp_path / "pytest.xml"
    coverage = tmp_path / "coverage.json"
    data = {
        "collected": nodes,
        "exit_code": 0,
        "deselected": [],
        "collection_errors": [],
        "reports": [],
    }
    collection.write_text(json.dumps(data))
    capture.write_text(
        json.dumps(
            {
                **data,
                "reports": [
                    {"nodeid": n, "when": s, "outcome": "passed", "xfail": False}
                    for n in nodes
                    for s in ("setup", "call", "teardown")
                ],
            }
        )
    )
    classes = [n.split("::")[0].removesuffix(".py").replace("/", ".") for n in nodes]
    cases = [f'<testcase classname="{c}" name="test_case"/>' for c in classes]
    xml.write_text(
        '<testsuite tests="6" failures="0" errors="0" skipped="0">'
        + "".join(cases)
        + "</testsuite>"
    )
    coverage.write_text(
        json.dumps(
            {
                "meta": {"branch_coverage": True},
                "totals": {
                    "covered_lines": 90,
                    "num_statements": 99,
                    "covered_branches": 1,
                    "num_branches": 1,
                    "percent_covered": 91,
                },
            }
        )
    )
    return collection, capture, xml, coverage


def test_complete_regression(reports):
    result = verify_regression(*reports)
    assert result["collection_count"] == 6
    assert result["result"] == "PASS"
    assert result["certification_claim"] is False


@pytest.mark.parametrize(
    "kind", ["reorder", "omit", "deselect", "error", "exit", "reports", "duplicate"]
)
def test_collection_mismatch(reports, kind):
    p = reports[0]
    data = json.loads(p.read_text())
    if kind == "reorder":
        data["collected"].reverse()
    elif kind == "omit":
        data["collected"].pop()
    elif kind == "deselect":
        data["deselected"] = ["other"]
    elif kind == "error":
        data["collection_errors"] = ["other"]
    elif kind == "exit":
        data["exit_code"] = 1
    elif kind == "reports":
        data["reports"] = [{}]
    else:
        data["collected"].append(data["collected"][0])
    p.write_text(json.dumps(data))
    with pytest.raises(ControlError, match="separate collection differs"):
        verify_regression(*reports)


def test_coverage_below_threshold(reports):
    p = reports[3]
    data = json.loads(p.read_text())
    data["totals"]["covered_lines"] = 88
    data["totals"]["percent_covered"] = 89
    p.write_text(json.dumps(data))
    with pytest.raises(ControlError, match="quality requirements"):
        verify_regression(*reports)
