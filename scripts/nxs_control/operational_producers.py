"""Gate-specific local operational receipts; external execution authority remains separate."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

COMMANDS = {
    "documentation": (("uv", "run", "python", "-m", "scripts.nxs_docs"),),
    "agent_handoff": (
        (
            "uv",
            "run",
            "python",
            "-m",
            "pytest",
            "tests/integration/test_agent_handoff.py",
            "--no-cov",
            "-q",
            "-p",
            "no:cacheprovider",
        ),
    ),
    "toolchain_consistency": (
        ("uv", "lock", "--check"),
        ("uv", "run", "python", "--version"),
        ("uv", "--version"),
    ),
}
RECEIPT = "local-operational-receipts.json"


def _validate_output(gate: str, stdout: list[str]) -> None:
    if gate == "documentation":
        valid = stdout[0].strip() == "NXS_DOC_STATUS=PASS"
    elif gate == "agent_handoff":
        valid = bool(re.search(r"(?m)^1 passed in [0-9.]+s(?: \([^\n]+\))?\s*$", stdout[0]))
    else:
        valid = bool(
            re.fullmatch(r"Python 3\.14\.\d+", stdout[1].strip())
            and re.fullmatch(r"uv 0\.11\.32(?: \([^\n]+\))?", stdout[2].strip())
        )
    if not valid:
        raise ControlError(f"operational output does not establish {gate}")


def produce(root: Path, directory: Path, phase: str, run_id: str) -> None:
    """Execute fixed commands, preserving full logs, only against a clean candidate."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ControlError("invalid operational run identity")
    if git(root, "status", "--porcelain"):
        raise ControlError("operational producer requires clean candidate")
    candidate = git(root, "rev-parse", "HEAD")
    prefix = f"runs/operational-{run_id}"
    run = directory / prefix
    run.mkdir(parents=True, exist_ok=False)
    receipt = directory / RECEIPT
    if receipt.exists() or receipt.is_symlink():
        raise ControlError("operational receipt already exists")
    entries: dict[str, Any] = {}
    with repository_worker_lease(root):
        for gate, commands in COMMANDS.items():
            results = []
            outputs = []
            for index, command in enumerate(commands):
                result = run_worker_command(root, command, timeout=1800)
                logs = {}
                for stream in ("stdout", "stderr"):
                    path = f"{prefix}/{gate}-{index}.{stream}.log"
                    raw = getattr(result, stream).encode("utf-8")
                    (directory / path).write_bytes(raw)
                    logs[stream] = {"path": path, "sha256": hashlib.sha256(raw).hexdigest()}
                results.append(
                    {"command": list(command), "exit_code": result.returncode, "logs": logs}
                )
                outputs.append(result.stdout)
            passed = all(item["exit_code"] == 0 for item in results)
            try:
                _validate_output(gate, outputs)
            except ControlError:
                passed = False
            entries[gate] = {"result": "PASS" if passed else "FAIL", "commands": results}
        if git(root, "rev-parse", "HEAD") != candidate or git(root, "status", "--porcelain"):
            raise ControlError("candidate changed during operational execution")
        write_json(
            receipt,
            {
                "phase": phase,
                "implementation_commit": candidate,
                "run_prefix": prefix,
                "assessments": entries,
            },
        )


def verify(directory: Path, phase: str, candidate: str, mandatory: set[str]) -> dict[str, str]:
    """Revalidate local operational receipts and return only their verified digests."""
    required = mandatory & COMMANDS.keys()
    if not required:
        return {}
    doc = load_json(_file(directory, RECEIPT))
    if doc.get("phase") != phase or doc.get("implementation_commit") != candidate:
        raise ControlError("operational receipt identity mismatch")
    prefix = doc.get("run_prefix")
    if not isinstance(prefix, str) or not re.fullmatch(r"runs/operational-[A-Za-z0-9_-]+", prefix):
        raise ControlError("invalid operational run prefix")
    entries = doc.get("assessments")
    if not isinstance(entries, dict) or set(entries) != set(COMMANDS):
        raise ControlError("invalid operational receipt inventory")
    digests = {RECEIPT: hashlib.sha256(_file(directory, RECEIPT).read_bytes()).hexdigest()}
    for gate in required:
        entry = entries[gate]
        if not isinstance(entry, dict) or entry.get("result") != "PASS":
            raise ControlError(f"operational gate not PASS: {gate}")
        rows = entry.get("commands")
        if not isinstance(rows, list) or len(rows) != len(COMMANDS[gate]):
            raise ControlError("operational command inventory mismatch")
        outputs = []
        for index, (row, command) in enumerate(zip(rows, COMMANDS[gate], strict=True)):
            if (
                not isinstance(row, dict)
                or row.get("command") != list(command)
                or type(row.get("exit_code")) is not int
                or row["exit_code"] != 0
            ):
                raise ControlError("operational command failed or mismatched")
            logs = row.get("logs")
            if not isinstance(logs, dict) or set(logs) != {"stdout", "stderr"}:
                raise ControlError("operational logs missing")
            for stream in ("stdout", "stderr"):
                name = f"{prefix}/{gate}-{index}.{stream}.log"
                raw = _file(directory, name).read_bytes()
                digest = hashlib.sha256(raw).hexdigest()
                if logs[stream] != {"path": name, "sha256": digest}:
                    raise ControlError("operational log receipt mismatch")
                digests[name] = digest
                if stream == "stdout":
                    outputs.append(raw.decode("utf-8"))
        _validate_output(gate, outputs)
    return digests
