"""Exact-candidate Gitleaks receipt consistency; not independent executor authority."""

from __future__ import annotations

import hashlib
import re
import shutil
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

RECEIPT = "secret-scan-receipt.json"
MODULE = "github.com/zricethezav/gitleaks/v8"
VERSION = "v8.28.0"
MODULE_SUM = "h1:XXeibrt4XbdrYm3FnzXR3uUPs9HbgGduroICjBl6PMw="


def _commands(binary: str) -> tuple[tuple[str, ...], ...]:
    return (
        ("go", "version", "-m", binary),
        (binary, "version"),
        ("git", "rev-list", "--count", "HEAD"),
        ("git", "log", "--format=commit:%H", "--name-only", "--diff-merges=first-parent", "HEAD"),
        (
            binary,
            "git",
            "--redact",
            "--no-color",
            "--no-banner",
            "--exit-code",
            "1",
            "--config",
            ".gitleaks.toml",
            "--log-opts=--diff-merges=first-parent HEAD",
        ),
    )


def _semantic(outputs: list[tuple[str, str]]) -> None:
    metadata, version, count, history, scan = outputs
    module_row = f"mod\t{MODULE}\t{VERSION}\t{MODULE_SUM}"
    if not any(line.strip() == module_row for line in metadata[0].splitlines()):
        raise ControlError("Gitleaks module identity mismatch")
    if version[0].strip() not in ("8.28.0", "v8.28.0", "version is set by build process"):
        raise ControlError("Gitleaks version mismatch")
    if not re.fullmatch(r"[1-9][0-9]*", count[0].strip()):
        raise ControlError("invalid candidate history count")
    parts = re.split(r"(?m)^commit:([0-9a-f]{40})$", history[0])
    commits = list(zip(parts[1::2], parts[2::2], strict=True))
    if len(commits) != int(count[0].strip()) or len({sha for sha, _ in commits}) != len(commits):
        raise ControlError("candidate history inventory mismatch")
    nonempty = sum(bool(paths.strip()) for _, paths in commits)
    scanned = re.findall(r"([0-9]+) commits scanned\.", scan[0] + "\n" + scan[1])
    if (
        scanned != [str(nonempty)]
        or nonempty == 0
        or not re.search(r"(?m)^.*\bno leaks found\s*$", scan[0] + "\n" + scan[1])
    ):
        raise ControlError(
            "secret scan does not establish clean nonempty candidate history diff scan"
        )


def produce(root: Path, directory: Path, phase: str, run_id: str) -> None:
    binary = shutil.which("gitleaks")
    if not binary:
        raise ControlError("pinned Gitleaks unavailable")
    executable = Path(binary).resolve()
    if not executable.is_file() or git(root, "status", "--porcelain"):
        raise ControlError("secret producer requires clean candidate and binary")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise ControlError("invalid secret scan run identity")
    candidate = git(root, "rev-parse", "HEAD")
    digest = hashlib.sha256(executable.read_bytes()).hexdigest()
    prefix = f"runs/secret-{run_id}"
    receipt = directory / RECEIPT
    if receipt.exists() or receipt.is_symlink():
        raise ControlError("secret scan receipt already exists")
    (directory / prefix).mkdir(parents=True, exist_ok=False)
    rows: list[dict[str, Any]] = []
    outputs = []
    with repository_worker_lease(root):
        for i, command in enumerate(_commands(str(executable))):
            result = run_worker_command(root, command, timeout=1800)
            logs = {}
            for stream in ("stdout", "stderr"):
                name = f"{prefix}/{i}.{stream}.log"
                raw = getattr(result, stream).encode("utf-8")
                (directory / name).write_bytes(raw)
                logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
            rows.append({"command": list(command), "exit_code": result.returncode, "logs": logs})
            outputs.append((result.stdout, result.stderr))
        if (
            git(root, "rev-parse", "HEAD") != candidate
            or git(root, "status", "--porcelain")
            or hashlib.sha256(executable.read_bytes()).hexdigest() != digest
        ):
            raise ControlError("secret producer identity changed")
        passed = all(row["exit_code"] == 0 for row in rows)
        try:
            _semantic(outputs)
        except ControlError:
            passed = False
        write_json(
            receipt,
            {
                "phase": phase,
                "implementation_commit": candidate,
                "run_prefix": prefix,
                "binary": str(executable),
                "binary_sha256": digest,
                "commands": rows,
                "result": "PASS" if passed else "FAIL",
            },
        )


def verify(directory: Path, phase: str, candidate: str) -> dict[str, str]:
    doc = load_json(_file(directory, RECEIPT))
    if doc.get("phase") != phase or doc.get("implementation_commit") != candidate:
        raise ControlError("secret receipt identity mismatch")
    if doc.get("result") != "PASS":
        raise ControlError("secret scan not PASS")
    prefix, binary, digest = (doc.get(key) for key in ("run_prefix", "binary", "binary_sha256"))
    if (
        not isinstance(prefix, str)
        or not re.fullmatch(r"runs/secret-[A-Za-z0-9_-]+", prefix)
        or not isinstance(binary, str)
        or not Path(binary).is_absolute()
        or Path(binary).name != "gitleaks"
        or not isinstance(digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", digest)
    ):
        raise ControlError("invalid secret producer identity")
    rows = doc.get("commands")
    commands = _commands(binary)
    if not isinstance(rows, list) or len(rows) != len(commands):
        raise ControlError("secret producer command inventory mismatch")
    hashes = {RECEIPT: hashlib.sha256(_file(directory, RECEIPT).read_bytes()).hexdigest()}
    outputs = []
    for i, (row, command) in enumerate(zip(rows, commands, strict=True)):
        if (
            not isinstance(row, dict)
            or row.get("command") != list(command)
            or type(row.get("exit_code")) is not int
            or row["exit_code"] != 0
        ):
            raise ControlError("secret producer command failed or mismatched")
        logs = row.get("logs")
        if not isinstance(logs, dict) or set(logs) != {"stdout", "stderr"}:
            raise ControlError("secret producer logs missing")
        decoded = []
        for stream in ("stdout", "stderr"):
            name = f"{prefix}/{i}.{stream}.log"
            raw = _file(directory, name).read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if logs[stream] != {"path": name, "sha256": sha}:
                raise ControlError("secret scan log receipt mismatch")
            hashes[name] = sha
            decoded.append(raw.decode("utf-8"))
        outputs.append((decoded[0], decoded[1]))
    _semantic(outputs)
    return hashes
