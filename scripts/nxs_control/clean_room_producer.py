"""Full clean-room archive consistency, never independent executor authority."""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.regression_producer import verify_regression
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

RECEIPT = "clean-room-qualification.json"
RAW = (
    "head-before.txt",
    "head-after.txt",
    "status-before.txt",
    "status-after.txt",
    "tree.txt",
    "stdout.log",
    "stderr.log",
    "exit.txt",
    "collection.json",
    "test-family-capture.json",
    "pytest.xml",
    "coverage.json",
    "steps.log",
    "execution.json",
)
STEPS = (
    "emulation",
    "frozen_sync",
    "lock",
    "validate",
    "format",
    "lint",
    "typing",
    "compose",
    "bootstrap",
    "upgrade",
    "migration_check",
    "schema",
    "sip_fixtures",
    "collection",
    "regression",
    "image",
    "nonroot",
    "multiarch",
    "live",
    "ready",
    "shutdown",
    "handoff",
)


def _command(path: str) -> list[str]:
    return ["env", f"NXS_CLEAN_ROOM_EVIDENCE_DIR={path}", "bash", "scripts/clean-room-evidence.sh"]


def build_receipt(
    directory: Path, phase: str, candidate: str, prefix: str, command: list[str]
) -> dict[str, Any]:
    if (
        not re.fullmatch(r"runs/clean-room-[A-Za-z0-9_-]+", prefix)
        or not re.fullmatch(r"NXS-P[0-9]{2}", phase)
        or not re.fullmatch(r"[0-9a-f]{40}", candidate)
        or not isinstance(command, list)
        or len(command) != 4
        or not isinstance(command[1], str)
        or not command[1].startswith("NXS_CLEAN_ROOM_EVIDENCE_DIR=/")
        or command != _command(command[1].split("=", 1)[1])
    ):
        raise ControlError("invalid clean-room execution identity")
    paths = {name: _file(directory, f"{prefix}/{name}") for name in RAW}
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in paths.items()}

    def read(name: str) -> str:
        return paths[name].read_text()

    root = directory.parents[2]
    if (
        read("head-before.txt").strip() != candidate
        or read("head-after.txt").strip() != candidate
        or read("status-before.txt").strip()
        or read("status-after.txt").strip()
        or read("tree.txt").strip() != git(root, "ls-tree", "-r", candidate)
        or read("exit.txt").strip() != "0"
        or read("stdout.log").splitlines()[-1:] != ["CLEAN_ROOM: PASS"]
        or read("steps.log").splitlines() != list(STEPS)
    ):
        raise ControlError("clean-room execution incomplete or candidate drift")
    if load_json(paths["execution.json"]) != {
        "phase": phase,
        "implementation_commit": candidate,
        "command": command,
        "exit_code": 0,
        "scope": "DEDICATED_LAB_EXECUTION_NOT_AUTHORITY",
    }:
        raise ControlError("clean-room command receipt mismatch")
    result = verify_regression(
        *(
            paths[n]
            for n in (
                "collection.json",
                "test-family-capture.json",
                "pytest.xml",
                "coverage.json",
            )
        )
    )
    if hashes != {
        name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in paths.items()
    }:
        raise ControlError("clean-room evidence changed during verification")
    return {
        "phase": phase,
        "implementation_commit": candidate,
        "result": "PASS",
        "scope": "CLEAN_ROOM_CONSISTENCY_NOT_INDEPENDENT_AUTHORITY",
        "certification_claim": False,
        "run_prefix": prefix,
        "command": command,
        "sha256": hashes,
        "collection_count": result["collection_count"],
        "summary": result["summary"],
    }


def verify(directory: Path, phase: str, candidate: str, gate_prefix: str) -> dict[str, str]:
    path = _file(directory, RECEIPT)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    doc = load_json(path)
    prefix, command = doc.get("run_prefix"), doc.get("command")
    if not isinstance(prefix, str) or not isinstance(command, list):
        raise ControlError("invalid clean-room receipt")
    if doc != build_receipt(directory, phase, candidate, prefix, command):
        raise ControlError("clean-room receipt disagrees with raw evidence")
    independent = load_json(_file(directory, f"{prefix}/collection.json"))
    normal = load_json(_file(directory, f"{gate_prefix}/collection.json"))
    for name in ("collection.json", "test-family-capture.json", "pytest.xml", "coverage.json"):
        if _file(directory, f"{prefix}/{name}").samefile(_file(directory, f"{gate_prefix}/{name}")):
            raise ControlError("clean-room must use independently archived files")
    if independent["collected"] != normal["collected"]:
        raise ControlError("clean-room collection differs from gate regression")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ControlError("clean-room receipt changed")
    return {RECEIPT: digest, **{f"{prefix}/{n}": h for n, h in doc["sha256"].items()}}


def produce(root: Path, archive: Path, phase: str) -> None:
    """Run on an explicitly dedicated fresh lab only; archive outside checkout."""
    candidate = git(root, "rev-parse", "HEAD")
    if os.environ.get("NXS_CLEAN_ROOM_DEDICATED_LAB") != "1":
        raise ControlError("clean-room requires explicit dedicated lab authorization")
    root, archive = root.resolve(), archive.absolute()
    if archive.resolve() != archive or archive.is_relative_to(root):
        raise ControlError("clean-room archive must be outside candidate checkout")
    if git(root, "status", "--porcelain", "--untracked-files=all") or (root / ".venv").exists():
        raise ControlError("clean-room requires fresh clean checkout without venv")
    archive.mkdir(parents=False, exist_ok=False)
    command = _command(str(archive))
    with repository_worker_lease(root):
        for name, value in (
            ("head-before.txt", candidate),
            ("status-before.txt", ""),
            ("tree.txt", git(root, "ls-tree", "-r", candidate)),
        ):
            (archive / name).write_text(value + "\n")
        result = run_worker_command(root, tuple(command), timeout=7200)
        (archive / "stdout.log").write_text(result.stdout)
        (archive / "stderr.log").write_text(result.stderr)
        (archive / "exit.txt").write_text(str(result.returncode))
        (archive / "head-after.txt").write_text(git(root, "rev-parse", "HEAD"))
        (archive / "status-after.txt").write_text(
            git(root, "status", "--porcelain", "--untracked-files=all")
        )
        write_json(
            archive / "execution.json",
            {
                "phase": phase,
                "implementation_commit": candidate,
                "command": command,
                "exit_code": result.returncode,
                "scope": "DEDICATED_LAB_EXECUTION_NOT_AUTHORITY",
            },
        )
        if result.returncode != 0:
            raise ControlError("clean-room execution failed; retain archive")
