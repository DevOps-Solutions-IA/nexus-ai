"""Independent validation of a single complete local gate producer run.

This validates local receipt consistency, not authenticity of its executor or
the operational and independent review gates. No phase state is mutated.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from scripts.nxs_control.closure_evidence import require_local_evidence
from scripts.nxs_control.core import ControlError, load_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.family_assessments import FAMILIES, reconcile_families
from scripts.nxs_control.local_assessments import DIRECT
from scripts.nxs_control.test_results import summarize_reports


def verify_local_producer(directory: Path, phase: str, candidate: str) -> dict[str, str]:
    from scripts.nxs_gate.__main__ import COMMANDS

    gates = load_json(_file(directory, "quality-gates.json"))
    tests = load_json(_file(directory, "tests.json"))
    mandatory = [name for name, _ in COMMANDS]
    # This synthetic matrix only supplies the local validator's gate-set shape.
    # It is never returned or written as closure evidence.
    require_local_evidence(
        phase,
        candidate,
        mandatory,
        gates,
        {
            "phase": phase,
            "implementation_commit": candidate,
            "result": "PASS",
            "gates": dict.fromkeys(mandatory, "PASS"),
            "mandatory_gate_count": len(mandatory),
            "missing_mandatory_gates": [],
        },
        tests,
    )
    artifacts = tests.get("artifacts")
    if not isinstance(artifacts, list) or len(artifacts) != 2:
        raise ControlError("invalid producer artifacts")
    xml, coverage = artifacts
    if not isinstance(xml, str) or not re.fullmatch(r"runs/gate-[A-Za-z0-9_-]+/pytest\.xml", xml):
        raise ControlError("invalid producer run identity")
    prefix = xml.removesuffix("/pytest.xml")
    if coverage != f"{prefix}/coverage.json":
        raise ControlError("mixed producer run artifacts")
    names = [
        xml,
        coverage,
        f"{prefix}/test-family-capture.json",
        f"{prefix}/test-family-assessments.json",
    ]
    for name, doc in (("quality-gates.json", gates), ("tests.json", tests)):
        archived = f"{prefix}/{name}"
        if load_json(_file(directory, archived)) != doc:
            raise ControlError("producer pointer differs from archive")
        names.extend((name, archived))
    for name, base_command in COMMANDS:
        detail = gates["details"][name]
        command = detail.get("command")
        if name == "tests":
            if not isinstance(command, list) or command[: len(base_command)] != list(base_command):
                raise ControlError("invalid pytest producer command")
            suffix = command[len(base_command) :]
            if len(suffix) != 5 or suffix[:2] != [
                "-p",
                "scripts.nxs_control.pytest_family_capture",
            ]:
                raise ControlError("invalid pytest producer options")
            for argument, flag, filename in zip(
                suffix[2:],
                ("--nxs-family-report=", "--junitxml=", "--cov-report=json:"),
                ("test-family-capture.json", "pytest.xml", "coverage.json"),
                strict=True,
            ):
                if (
                    not isinstance(argument, str)
                    or not argument.startswith(flag)
                    or not argument.removeprefix(flag).endswith(f"/{prefix}/{filename}")
                ):
                    raise ControlError("pytest command refers to another run")
        elif command != list(base_command):
            raise ControlError("invalid static producer command")
        logs = detail.get("logs")
        if not isinstance(logs, dict) or set(logs) != {"stdout", "stderr"}:
            raise ControlError("missing producer logs")
        for stream, receipt in logs.items():
            path = f"{prefix}/{name}.{stream}.log"
            if not isinstance(receipt, dict) or receipt.get("path") != path:
                raise ControlError("mixed producer log paths")
            digest = hashlib.sha256(_file(directory, path).read_bytes()).hexdigest()
            if receipt.get("sha256") != digest:
                raise ControlError("producer log digest mismatch")
            names.append(path)
    summary = summarize_reports(_file(directory, xml), _file(directory, coverage))
    if any(tests.get(key) != value for key, value in summary.items()):
        raise ControlError("producer raw reports mismatch")
    families = reconcile_families(_file(directory, names[2]), _file(directory, xml))
    expected = {
        **families,
        "phase": phase,
        "implementation_commit": candidate,
        "scope": "TEST_FAMILY_EXECUTION_NOT_CLOSURE",
    }
    if load_json(_file(directory, names[3])) != expected:
        raise ControlError("family assessment differs from raw capture")
    if (
        families["result"] != "PASS"
        or families["passed"] != summary["passed"]
        or any(families["families"][name]["result"] != "PASS" for name in FAMILIES)
    ):
        raise ControlError("required test family not approved")
    return {name: hashlib.sha256(_file(directory, name).read_bytes()).hexdigest() for name in names}


def local_gate_sources(run_prefix: str) -> dict[str, str]:
    """Identify the specific validated producer field for each local gate."""
    return {
        **{name: f"{run_prefix}/quality-gates.json#details.{name}" for name in DIRECT},
        "coverage": f"{run_prefix}/tests.json#coverage_percent",
        **{name: f"{run_prefix}/test-family-assessments.json#families.{name}" for name in FAMILIES},
    }
