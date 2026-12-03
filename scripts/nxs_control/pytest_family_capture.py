"""Opt-in pytest observer; never changes collection or test outcomes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest


class FamilyCapture:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.collected: list[str] = []
        self.deselected: list[str] = []
        self.collection_errors: list[str] = []
        self.reports: list[dict[str, Any]] = []

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        self.collected = [item.nodeid for item in session.items]

    def pytest_deselected(self, items: list[pytest.Item]) -> None:
        self.deselected.extend(item.nodeid for item in items)

    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed or report.skipped:
            self.collection_errors.append(report.nodeid)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        self.reports.append(
            {
                "nodeid": report.nodeid,
                "when": report.when,
                "outcome": report.outcome,
                "xfail": bool(getattr(report, "wasxfail", False)),
            }
        )

    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        with self.path.open("x", encoding="utf-8") as stream:
            json.dump(
                {
                    "exit_code": int(exitstatus),
                    "collected": self.collected,
                    "deselected": self.deselected,
                    "collection_errors": self.collection_errors,
                    "reports": self.reports,
                },
                stream,
                indent=2,
                sort_keys=True,
            )
            stream.write("\n")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--nxs-family-report", action="store", default=None)


def pytest_configure(config: pytest.Config) -> None:
    path = config.getoption("--nxs-family-report")
    if path:
        config.pluginmanager.register(FamilyCapture(Path(path)), "nxs-family-capture-instance")
