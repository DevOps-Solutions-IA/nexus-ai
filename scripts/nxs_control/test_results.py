"""Derive test evidence from the actual pytest and coverage machine reports."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from scripts.nxs_control.core import ControlError, load_json


def summarize_reports(xml: Path, coverage: Path) -> dict[str, Any]:
    try:
        if xml.stat().st_size > 64 * 1024 * 1024:
            raise ControlError("pytest XML exceeds report budget")
        raw = xml.read_text(encoding="utf-8")
        if "<!DOCTYPE" in raw.upper() or "<!ENTITY" in raw.upper():
            raise ControlError("DTD or entity declaration not allowed")
        tree = ElementTree.fromstring(raw)  # noqa: S314 - local bounded UTF-8 report; DTD/entity rejected
        suites = [tree] if tree.tag == "testsuite" else list(tree.findall("testsuite"))
        if len(suites) != 1:
            raise ControlError("expected one pytest suite")
        suite = suites[0]
        cases = list(suite.findall("testcase"))
        total = int(suite.attrib["tests"])
        counts = {
            "failed": int(suite.attrib["failures"]),
            "errors": int(suite.attrib["errors"]),
            "skipped": int(suite.attrib["skipped"]),
        }
        if total <= 0 or total != len(cases) or any(v < 0 for v in counts.values()):
            raise ControlError("invalid pytest report counts")
        for name, tag in (("failed", "failure"), ("errors", "error"), ("skipped", "skipped")):
            if counts[name] != sum(case.find(tag) is not None for case in cases):
                raise ControlError("pytest summary disagrees with test cases")
        passed = sum(
            not any(case.find(tag) is not None for tag in ("failure", "error", "skipped"))
            for case in cases
        )
        doc = load_json(coverage)
        if doc["meta"]["branch_coverage"] is not True:
            raise ControlError("branch coverage required")
        totals = doc["totals"]
        keys = ("covered_lines", "num_statements", "covered_branches", "num_branches")
        if any(type(totals[k]) is not int or totals[k] < 0 for k in keys):
            raise ControlError("invalid coverage counts")
        denominator = totals["num_statements"] + totals["num_branches"]
        if (
            denominator <= 0
            or totals["covered_lines"] > totals["num_statements"]
            or totals["covered_branches"] > totals["num_branches"]
        ):
            raise ControlError("invalid coverage denominator")
        percent = 100 * (totals["covered_lines"] + totals["covered_branches"]) / denominator
        reported = totals["percent_covered"]
        if (
            isinstance(reported, bool)
            or not isinstance(reported, (int, float))
            or not math.isclose(percent, reported, abs_tol=0.01)
        ):
            raise ControlError("coverage percentage disagrees with counts")
        return {"passed": passed, **counts, "coverage_percent": percent}
    except (OSError, ValueError, KeyError, TypeError, ElementTree.ParseError) as exc:
        raise ControlError("missing or invalid raw test reports") from exc
