"""Synthetic reports exercise missing and failed prerequisite rejection."""

import json

import pytest

from scripts.nxs_control.core import ControlError
from scripts.nxs_control.governance_prerequisites import REQUIRED_CASES, verify_prerequisites


def _reports(tmp_path, nodes, *, exit_code=0):
    capture = tmp_path / "capture.json"
    xml = tmp_path / "result.xml"
    capture.write_text(
        json.dumps(
            {
                "collected": nodes,
                "deselected": [],
                "collection_errors": [],
                "exit_code": exit_code,
                "reports": [
                    {"nodeid": node, "when": stage, "outcome": "passed", "xfail": False}
                    for node in nodes
                    for stage in ("setup", "call", "teardown")
                ],
            }
        )
    )
    cases = []
    for node in nodes:
        path, name = node.split("::")
        cls = path.removesuffix(".py").replace("/", ".")
        cases.append(f'<testcase classname="{cls}" name="{name}"/>')
    xml.write_text("<testsuite>" + "".join(cases) + "</testsuite>")
    return capture, xml


def test_prerequisites_never_grant_authority(tmp_path):
    nodes = sorted({node for cases in REQUIRED_CASES.values() for node in cases})
    receipt = verify_prerequisites(*_reports(tmp_path, nodes))
    assert receipt["certification_claim"] is False
    assert len(receipt["gates"]) == 6
    assert all(v["operational_authority"] == "PENDING" for v in receipt["gates"].values())


@pytest.mark.parametrize("gate", sorted(REQUIRED_CASES))
def test_missing_mandatory_case_rejected(tmp_path, gate):
    nodes = {node for cases in REQUIRED_CASES.values() for node in cases}
    nodes.remove(REQUIRED_CASES[gate][0])
    with pytest.raises(ControlError, match="prerequisites missing"):
        verify_prerequisites(*_reports(tmp_path, sorted(nodes)))


def test_failed_run_rejected(tmp_path):
    nodes = sorted({node for cases in REQUIRED_CASES.values() for node in cases})
    with pytest.raises(ControlError, match="incomplete or failed"):
        verify_prerequisites(*_reports(tmp_path, nodes, exit_code=1))
