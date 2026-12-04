"""Exact image build, non-root probe and vulnerability-scan receipts.

These are consistency contracts, not authenticated executor or global custody.
Each architecture needs its own real producer run; no historical promotion.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

SCANNER = (
    "aquasec/trivy:0.74.0@sha256:62b1e65e8869bc4b4c6aa4fa2b21595256c7c2f6018a9d9ad61caf87187c1969"
)
MACHINES = {"amd64": "x86_64", "arm64": "aarch64"}
PROBE = "import os,platform; print(platform.machine(),os.getuid(),os.getgid())"
GATES = frozenset({"docker_build", "non_root_runtime", "container_scan"})


def _identity(candidate: str, arch: str, run_id: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{40}", candidate) or arch not in MACHINES:
        raise ControlError("invalid container candidate or architecture")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", run_id):
        raise ControlError("invalid container run identity")
    return f"nexus-ai:nxs-{candidate[:12]}-{arch}-{run_id}"


def _commands(tag: str, arch: str, image: str) -> tuple[tuple[str, ...], ...]:
    return (
        ("docker", "build", "--pull", "--platform", f"linux/{arch}", "--tag", tag, "."),
        ("docker", "image", "inspect", tag, "--format", "{{json .}}"),
        (
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--platform",
            f"linux/{arch}",
            "--entrypoint",
            "/opt/venv/bin/python",
            image,
            "-c",
            PROBE,
        ),
        (
            "docker",
            "run",
            "--rm",
            "-v",
            "/var/run/docker.sock:/var/run/docker.sock:ro",
            SCANNER,
            "image",
            "--scanners",
            "vuln",
            "--format",
            "json",
            "--exit-code",
            "1",
            "--severity",
            "HIGH,CRITICAL",
            image,
        ),
    )


def _semantic(arch: str, image: str, outputs: list[str]) -> None:
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise ControlError("invalid immutable image id")
    try:
        info = json.loads(outputs[1])
        scan = json.loads(outputs[3])
        if (
            info["Id"] != image
            or info["Architecture"] != arch
            or info["Os"] != "linux"
            or info["Config"]["User"] != "65532:65532"
        ):
            raise ControlError("container image identity mismatch")
        if outputs[2].split() != [MACHINES[arch], "65532", "65532"]:
            raise ControlError("effective runtime identity mismatch")
        if scan["Metadata"]["ImageID"] != image or scan["ArtifactType"] != "container_image":
            raise ControlError("scanner image identity mismatch")
        results = scan["Results"]
        if not isinstance(results, list) or not results:
            raise ControlError("empty scanner results")
        if not any(r.get("Class") == "os-pkgs" for r in results):
            raise ControlError("missing OS scan inventory")
        if not any(
            r.get("Class") == "lang-pkgs" and r.get("Type") == "python-pkg" for r in results
        ):
            raise ControlError("missing Python scan inventory")
        for row in results:
            findings = row.get("Vulnerabilities", [])
            if not isinstance(findings, list) or findings:
                raise ControlError("scanner reported vulnerabilities or invalid results")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ControlError("malformed container producer output") from exc


def produce(root: Path, directory: Path, phase: str, arch: str, run_id: str) -> Path:
    """Execute fixed commands on a clean exact tree, preserving full outputs."""
    candidate = git(root, "rev-parse", "HEAD")
    tag = _identity(candidate, arch, run_id)
    if git(root, "status", "--porcelain"):
        raise ControlError("container producer requires clean candidate")
    directory.mkdir(parents=True, exist_ok=False)
    rows: list[dict[str, Any]] = []
    outputs = []
    image = ""
    with repository_worker_lease(root):
        existing = run_worker_command(root, ("docker", "image", "inspect", tag), timeout=30)
        if existing.returncode == 0:
            raise ControlError("container build tag already exists")
        for i in range(4):
            command = _commands(tag, arch, image)[i]
            result = run_worker_command(root, command, timeout=1800)
            logs = {}
            for stream in ("stdout", "stderr"):
                name = f"{i}.{stream}.log"
                raw = getattr(result, stream).encode("utf-8")
                (directory / name).write_bytes(raw)
                logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
            rows.append({"command": list(command), "exit_code": result.returncode, "logs": logs})
            outputs.append(result.stdout)
            if result.returncode != 0:
                break
            if i == 1:
                image = json.loads(result.stdout)["Id"]
                if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
                    raise ControlError("invalid immutable image id")
        passed = len(rows) == 4 and all(r["exit_code"] == 0 for r in rows)
        if passed:
            try:
                _semantic(arch, image, outputs)
            except ControlError:
                passed = False
        if git(root, "rev-parse", "HEAD") != candidate or git(root, "status", "--porcelain"):
            raise ControlError("container candidate changed during execution")
        path = directory / "receipt.json"
        write_json(
            path,
            {
                "phase": phase,
                "implementation_commit": candidate,
                "architecture": arch,
                "run_id": run_id,
                "image": image,
                "tag": tag,
                "commands": rows,
                "result": "PASS" if passed else "FAIL",
            },
        )
        return path


def verify(directory: Path, phase: str, candidate: str, arch: str) -> dict[str, str]:
    """Recompute raw evidence consistency and reject stale, swapped or failed images."""
    doc = load_json(_file(directory, "receipt.json"))
    if (
        doc.get("phase") != phase
        or doc.get("implementation_commit") != candidate
        or doc.get("architecture") != arch
        or doc.get("result") != "PASS"
    ):
        raise ControlError("container receipt identity or result mismatch")
    run_id, image = doc.get("run_id"), doc.get("image")
    if not isinstance(run_id, str) or not isinstance(image, str):
        raise ControlError("invalid container receipt identifiers")
    tag = _identity(candidate, arch, run_id)
    if doc.get("tag") != tag:
        raise ControlError("container tag mismatch")
    commands = _commands(tag, arch, image)
    rows = doc.get("commands")
    if not isinstance(rows, list) or len(rows) != len(commands):
        raise ControlError("container command inventory mismatch")
    digests = {
        "receipt.json": hashlib.sha256(_file(directory, "receipt.json").read_bytes()).hexdigest()
    }
    outputs = []
    for i, (row, command) in enumerate(zip(rows, commands, strict=True)):
        if (
            not isinstance(row, dict)
            or row.get("command") != list(command)
            or type(row.get("exit_code")) is not int
            or row["exit_code"] != 0
        ):
            raise ControlError("container command mismatch or failure")
        logs = row.get("logs")
        if not isinstance(logs, dict) or set(logs) != {"stdout", "stderr"}:
            raise ControlError("container logs missing")
        for stream in ("stdout", "stderr"):
            name = f"{i}.{stream}.log"
            raw = _file(directory, name).read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if logs[stream] != {"path": name, "sha256": digest}:
                raise ControlError("container log digest mismatch")
            digests[name] = digest
            if stream == "stdout":
                outputs.append(raw.decode("utf-8"))
    _semantic(arch, image, outputs)
    return digests


MULTIARCH_RECEIPT = "container-qualification.json"


def verify_multiarch(directory: Path, phase: str, candidate: str) -> dict[str, str]:
    """Require distinct, verified image receipts for both supported architectures."""
    path = _file(directory, MULTIARCH_RECEIPT)
    doc = load_json(path)
    if (
        doc.get("phase") != phase
        or doc.get("implementation_commit") != candidate
        or doc.get("result") != "PASS"
    ):
        raise ControlError("multiarch receipt identity or result mismatch")
    refs = doc.get("architectures")
    if not isinstance(refs, dict) or set(refs) != set(MACHINES):
        raise ControlError("both container architectures required")
    digests = {MULTIARCH_RECEIPT: hashlib.sha256(path.read_bytes()).hexdigest()}
    ids = set()
    for arch, ref in refs.items():
        if not isinstance(ref, str) or not re.fullmatch(
            rf"runs/container-{arch}-[a-z0-9][a-z0-9-]{{0,39}}/receipt\.json", ref
        ):
            raise ControlError("invalid architecture receipt path")
        receipt = _file(directory, ref)
        prefix = str(Path(ref).parent)
        raw = load_json(receipt)
        if ref != f"runs/container-{arch}-{raw.get('run_id')}/receipt.json":
            raise ControlError("architecture run identity mismatch")
        hashes = verify(receipt.parent, phase, candidate, arch)
        for name, digest in hashes.items():
            full = f"{prefix}/{name}"
            if hashlib.sha256(_file(directory, full).read_bytes()).hexdigest() != digest:
                raise ControlError("container receipt changed during verification")
            digests[full] = digest
        ids.add(raw["image"])
    if len(ids) != len(MACHINES):
        raise ControlError("architectures cannot share image identity")
    return digests
