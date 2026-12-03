"""Reconcile test families with captured node IDs and the machine JUnit report."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from scripts.nxs_control.core import ControlError, load_json

FAMILIES = {
    "unit_tests": "tests/unit/",
    "integration_tests": "tests/integration/",
    "contract_tests": "tests/contracts/",
    "security_tests": "tests/security/",
    "concurrency_tests": "tests/concurrency/",
    "resilience_tests": "tests/resilience/",
}


def _xml_key(nodeid: str) -> tuple[str, str]:
    # Parameter IDs may contain "::"; split the address before its parameters.
    address, sep, params = nodeid.partition("[")
    path, *names = address.split("::")
    if not names or not path.endswith(".py"):
        raise ControlError("unexpected test node identity")
    classname = ".".join([path.removesuffix(".py").replace("/", "."), *names[:-1]])
    return classname, names[-1] + (sep + params if sep else "")


def reconcile_families(capture: Path, xml: Path) -> dict[str, Any]:
    """Require the same nonempty set of test cases in collection, reports and XML.

    This is evidence of test-family execution, not proof of all operational gates.
    Failed or incomplete runs are retained as BLOCK, not selectively promoted.
    """
    doc = load_json(capture)
    collected = doc.get("collected")
    reports = doc.get("reports")
    if (
        not isinstance(collected, list)
        or not collected
        or any(not isinstance(n, str) or not n.startswith("tests/") for n in collected)
        or len(set(collected)) != len(collected)
        or not isinstance(reports, list)
    ):
        raise ControlError("invalid captured collection")
    if doc.get("deselected") != [] or doc.get("collection_errors") != []:
        raise ControlError("test collection incomplete")
    expected = Counter(_xml_key(node) for node in collected)
    if any(count != 1 for count in expected.values()):
        raise ControlError("ambiguous XML test identities")
    if xml.stat().st_size > 64 * 1024 * 1024:
        raise ControlError("XML exceeds report budget")
    raw = xml.read_text(encoding="utf-8")
    if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
        raise ControlError("unsafe XML")
    tree = ElementTree.fromstring(raw)  # noqa: S314 - bounded local report, DTD rejected
    cases = list(tree.iter("testcase"))
    if Counter((c.get("classname", ""), c.get("name", "")) for c in cases) != expected:
        raise ControlError("JUnit cases differ from captured collection")
    stages: dict[str, dict[str, str]] = {node: {} for node in collected}
    for report in reports:
        if not isinstance(report, dict):
            raise ControlError("invalid stage report")
        node, stage, outcome = (report.get(k) for k in ("nodeid", "when", "outcome"))
        if (
            not isinstance(node, str)
            or node not in stages
            or stage not in ("setup", "call", "teardown")
            or outcome not in ("passed", "failed", "skipped")
            or type(report.get("xfail")) is not bool
            or stage in stages[node]
        ):
            raise ControlError("invalid or duplicate test stage")
        stages[node][stage] = "xfail" if report["xfail"] else outcome
    passed = {
        node
        for node, values in stages.items()
        if values == dict.fromkeys(("setup", "call", "teardown"), "passed")
    }
    xml_passed = {
        (c.get("classname", ""), c.get("name", ""))
        for c in cases
        if not any(c.find(tag) is not None for tag in ("failure", "error", "skipped"))
    }
    if {_xml_key(node) for node in passed} != xml_passed:
        raise ControlError("JUnit outcomes differ from captured reports")
    complete = (
        type(doc.get("exit_code")) is int
        and doc["exit_code"] == 0
        and len(passed) == len(collected)
    )
    families = {}
    for name, prefix in FAMILIES.items():
        nodes = {node for node in collected if node.startswith(prefix)}
        families[name] = {
            "collected": len(nodes),
            "passed": len(nodes & passed),
            "result": "PASS" if complete and nodes else "PENDING" if not nodes else "FAIL",
        }
    return {
        "result": "PASS" if complete else "FAIL",
        "collected": len(collected),
        "passed": len(passed),
        "families": families,
        "certification_claim": False,
    }
