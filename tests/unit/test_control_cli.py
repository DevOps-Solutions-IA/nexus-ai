"""Coverage for the control-system command entrypoints."""

from __future__ import annotations

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from scripts.nxs_close.__main__ import main as close_main
from scripts.nxs_gate.__main__ import run_gate
from scripts.nxs_guard.__main__ import main as guard_main
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import main as state_main
from scripts.nxs_state.__main__ import transition
from scripts.nxs_validate.__main__ import main as validate_main


def test_validate_main_on_real_repo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(Path(__file__).parents[2])
    assert validate_main() == 0


def test_validate_main_reports_failure(
    lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (lifecycle_repo / ".nxs/project-state.json").write_text("{", encoding="utf-8")
    monkeypatch.chdir(lifecycle_repo)
    assert validate_main() == 1


def test_guard_main_json_and_text(lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(lifecycle_repo)
    assert guard_main(["--phase", "NXS-P01", "--branch", "feat/nxs-p01-backend-core"]) == 0
    assert guard_main(["--phase", "NXS-P01", "--branch", "wrong", "--json"]) == 2
    assert guard_main(["--infer-phase", "--branch", "feat/nxs-p01-backend-core"]) == 0
    assert guard_main(["--infer-phase", "--branch", "not-a-phase-branch"]) == 2


def test_state_main_accept_and_reject(
    lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(lifecycle_repo)
    monkeypatch.setattr("sys.argv", ["nxs_state", "NXS-P02", "BLOCKED"])
    assert state_main() == 0
    monkeypatch.setattr("sys.argv", ["nxs_state", "NXS-P00", "READY"])
    assert state_main() == 2


def test_close_main_blocks_without_evidence(
    lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    monkeypatch.chdir(lifecycle_repo)
    monkeypatch.setattr(
        "sys.argv", ["nxs_close", "--phase", "NXS-P01", "--implementation-commit", "a" * 40]
    )
    assert close_main() == 2


def test_close_main_succeeds(
    lifecycle_repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    seed_evidence: Callable[..., None],
    commit_all: Callable[[str], str],
) -> None:
    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    sha = commit_all("impl")
    seed_evidence("NXS-P01")
    monkeypatch.chdir(lifecycle_repo)
    monkeypatch.setattr(
        "sys.argv", ["nxs_close", "--phase", "NXS-P01", "--implementation-commit", sha]
    )
    assert close_main() == 0


@pytest.mark.parametrize("capture_mode", ["valid", "missing", "failed"])
def test_run_gate_aggregates(
    lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch, capture_mode: str
) -> None:
    calls: list[list[str]] = []
    import json

    real_run = subprocess.run

    def fake_run(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        if command[0] == "git":
            return real_run(command, **_kwargs)
        calls.append(command)
        from scripts.nxs_control.family_assessments import FAMILIES
        from scripts.nxs_control.governance_prerequisites import REQUIRED_CASES

        nodes = [f"{prefix}test_synthetic.py::synthetic" for prefix in FAMILIES.values()]
        nodes += sorted({node for required in REQUIRED_CASES.values() for node in required})
        classes = [
            (node.split("::")[0].removesuffix(".py").replace("/", "."), node.split("::")[1])
            for node in nodes
        ]
        for arg in command:
            if arg.startswith("--junitxml="):
                Path(arg.split("=", 1)[1]).write_text(
                    f'<testsuite tests="{len(nodes)}" failures="0" errors="0" skipped="0">'
                    + "".join(
                        f'<testcase classname="{cls}" name="{name}"/>' for cls, name in classes
                    )
                    + "</testsuite>"
                )
            elif arg.startswith("--nxs-family-report=") and capture_mode != "missing":
                Path(arg.split("=", 1)[1]).write_text(
                    json.dumps(
                        {
                            "collected": nodes,
                            "deselected": [],
                            "collection_errors": [],
                            "exit_code": 0,
                            "reports": []
                            if "--collect-only" in command
                            else [
                                {
                                    "nodeid": node,
                                    "when": stage,
                                    "outcome": "failed"
                                    if capture_mode == "failed" and stage == "call"
                                    else "passed",
                                    "xfail": False,
                                }
                                for node in nodes
                                for stage in ("setup", "call", "teardown")
                            ],
                        }
                    )
                )
            elif arg.startswith("--cov-report=json:"):
                Path(arg.split(":", 1)[1]).write_text(
                    json.dumps(
                        {
                            "meta": {"branch_coverage": True},
                            "totals": {
                                "covered_lines": 90,
                                "num_statements": 99,
                                "covered_branches": 1,
                                "num_branches": 1,
                                "percent_covered": 91.0,
                            },
                        }
                    )
                )
        return subprocess.CompletedProcess(command, 0, stdout="ok", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    evidence = run_gate(lifecycle_repo, "NXS-P01")
    assert evidence["result"] == ("PASS" if capture_mode == "valid" else "FAIL")
    assert (
        evidence["implementation_commit"]
        == real_run(
            ["git", "rev-parse", "HEAD"],
            cwd=lifecycle_repo,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
    assert (lifecycle_repo / ".nxs/evidence/NXS-P01/quality-gates.json").exists()
    assert calls


def test_run_gate_reports_failure(lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    real_run = subprocess.run

    def fake_run(command: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        if command[0] == "git":
            return real_run(command, **_kwargs)
        return subprocess.CompletedProcess(command, 1, stdout="", stderr="boom")

    monkeypatch.setattr(subprocess, "run", fake_run)
    evidence = run_gate(lifecycle_repo, "NXS-P01")
    assert evidence["result"] == "FAIL"
    assert evidence["decision_eligibility"] == "NO_GO"
