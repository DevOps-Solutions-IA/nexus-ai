"""Fixed runtime command receipts. Local consistency, not executor authority."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git, load_json, write_json
from scripts.nxs_control.evidence_integrity import _file
from scripts.nxs_control.worker_custody import repository_worker_lease, run_worker_command

TRACE = "runtime-commands.json"
PORTS = (35432, 36379, 34222, 38222)
HTTP_PROBE = (
    "import sys,urllib.request;"
    "r=urllib.request.urlopen('http://127.0.0.1:8080/health/'+sys.argv[1],timeout=5);"
    "print(r.status);print(r.read().decode())"
)


def plan(project: str, image: str, arch: str) -> dict[str, tuple[str, ...]]:
    if (
        not re.fullmatch(r"nxs-runtime-[a-z0-9][a-z0-9-]{0,30}", project)
        or not re.fullmatch(r"sha256:[0-9a-f]{64}", image)
        or arch not in {"amd64", "arm64"}
    ):
        raise ControlError("invalid runtime command identity")
    pg, cache, nats, http = PORTS
    compose = (
        "env",
        f"NXS_POSTGRES_PORT={pg}",
        f"NXS_VALKEY_PORT={cache}",
        f"NXS_NATS_PORT={nats}",
        f"NXS_NATS_HTTP_PORT={http}",
        "docker",
        "compose",
        "-p",
        project,
    )
    env = (
        "env",
        "NXS_ENVIRONMENT=test",
        f"NXS_DATABASE__DSN=postgresql+asyncpg://nexus_runtime:local-runtime-only@127.0.0.1:{pg}/nexus_local",
        f"NXS_DATABASE__MIGRATION_DSN=postgresql+asyncpg://nexus_migration:local-migration-only@127.0.0.1:{pg}/nexus_local",
        f"NXS_CACHE__URL=redis://127.0.0.1:{cache}/0",
        f"NXS_MESSAGING__URL=nats://127.0.0.1:{nats}",
        "uv",
        "run",
        "--frozen",
    )
    app = f"{project}-app"
    return {
        "head.sha": ("git", "rev-parse", "HEAD"),
        "volumes-before.txt": ("docker", "volume", "ls", "-q"),
        "compose.log": (*compose, "up", "-d", "--wait"),
        "volumes-start.txt": ("docker", "volume", "ls", "-q"),
        "bootstrap.log": (*env, "python", "-m", "scripts.nxs_dbadmin", "bootstrap"),
        "upgrade.log": (*env, "alembic", "upgrade", "head"),
        "alembic-check.log": (*env, "alembic", "check"),
        "schema.log": (*env, "python", "-m", "scripts.nxs_schema_guard"),
        "container.id": (
            "docker",
            "run",
            "--detach",
            "--name",
            app,
            "--platform",
            f"linux/{arch}",
            "--network",
            f"{project}_default",
            "--env",
            "NXS_ENVIRONMENT=local",
            "--env",
            "NXS_DATABASE__DSN=postgresql+asyncpg://nexus_runtime:local-runtime-only@postgres:5432/nexus_local",
            "--env",
            "NXS_CACHE__URL=redis://valkey:6379/0",
            "--env",
            "NXS_MESSAGING__URL=nats://nats:4222",
            "--env",
            "NXS_AUTH__ALLOW_EPHEMERAL_SIGNING_KEY=true",
            image,
        ),
        "container-inspect-id.txt": ("docker", "inspect", app, "--format", "{{.Id}}"),
        "runtime-identity.txt": (
            "docker",
            "inspect",
            app,
            "--format",
            "{{.Image}} {{.Config.User}}",
        ),
        "health-state.json": ("docker", "inspect", app, "--format", "{{json .State.Health}}"),
        "live.response": ("docker", "exec", app, "/opt/venv/bin/python", "-c", HTTP_PROBE, "live"),
        "ready.response": (
            "docker",
            "exec",
            app,
            "/opt/venv/bin/python",
            "-c",
            HTTP_PROBE,
            "ready",
        ),
        "app-stop.log": ("docker", "stop", "--time", "15", app),
        "app-state.json": ("docker", "inspect", app, "--format", "{{json .State}}"),
        "app.log": ("docker", "logs", app),
        "stop.log": (*compose, "stop"),
        "volumes-end.txt": ("docker", "volume", "ls", "-q"),
        "post-status.txt": ("git", "status", "--porcelain"),
        "head-after.sha": ("git", "rev-parse", "HEAD"),
    }


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _derive(name: str, stdout: bytes, stderr: bytes) -> dict[str, bytes]:
    if name in {"live.response", "ready.response"}:
        code, sep, body = stdout.partition(b"\n")
        if not sep or code != b"200":
            raise ControlError("runtime HTTP probe unsuccessful")
        prefix = name.split(".")[0]
        return {f"{prefix}.code": code + b"\n", f"{prefix}.json": body}
    if name in {"bootstrap.log", "upgrade.log", "alembic-check.log", "app.log"}:
        return {name: stdout + stderr}
    return {name: stdout}


def verify_commands(
    directory: Path, phase: str, candidate: str, image: str, arch: str
) -> dict[str, str]:
    path = _file(directory, TRACE)
    original = _sha(path.read_bytes())
    doc = load_json(path)
    if (
        doc.get("phase") != phase
        or doc.get("implementation_commit") != candidate
        or doc.get("image") != image
        or doc.get("architecture") != arch
        or doc.get("scope") != "RUNTIME_COMMAND_CONSISTENCY_NOT_AUTHORITY"
        or not isinstance(doc.get("project"), str)
    ):
        raise ControlError("runtime command receipt identity mismatch")
    expected = plan(doc["project"], image, arch)
    rows = doc.get("commands")
    if not isinstance(rows, list) or len(rows) != len(expected):
        raise ControlError("runtime command inventory incomplete")
    digests = {TRACE: original}
    for i, ((name, command), row) in enumerate(zip(expected.items(), rows, strict=True)):
        if (
            not isinstance(row, dict)
            or row.get("name") != name
            or row.get("command") != list(command)
            or type(row.get("exit_code")) is not int
            or row["exit_code"] != 0
        ):
            raise ControlError("runtime command mismatch or failure")
        values = []
        for stream in ("stdout", "stderr"):
            ref = f"command-{i}.{stream}.log"
            raw = _file(directory, ref).read_bytes()
            digest = _sha(raw)
            if row.get(stream) != {"path": ref, "sha256": digest}:
                raise ControlError("runtime command log digest mismatch")
            values.append(raw)
            digests[ref] = digest
        for ref, raw in _derive(name, *values).items():
            if _file(directory, ref).read_bytes() != raw:
                raise ControlError("runtime raw evidence differs from command output")
            digests[ref] = _sha(raw)
    container = _file(directory, "container.id").read_text().strip()
    if (
        not re.fullmatch(r"[0-9a-f]{64}", container)
        or _file(directory, "container-inspect-id.txt").read_text().strip() != container
        or _file(directory, "head.sha").read_text().strip() != candidate
        or _file(directory, "head-after.sha").read_text().strip() != candidate
        or _file(directory, "post-status.txt").read_text().strip()
    ):
        raise ControlError("runtime command identity or candidate drift")
    if _file(directory, "validation.exit").read_text().strip() != "0":
        raise ControlError("runtime command sequence incomplete")
    if _sha(path.read_bytes()) != original:
        raise ControlError("runtime command receipt changed")
    if any(_sha(_file(directory, n).read_bytes()) != h for n, h in digests.items()):
        raise ControlError("runtime command artifacts changed")
    return digests


def produce(
    root: Path,
    directory: Path,
    phase: str,
    candidate: str,
    arch: str,
    image_receipt: Path,
    project: str,
) -> Path:
    """Run in a new isolated Compose project; keep all volumes and stopped containers."""
    from scripts.nxs_control.container_producer import verify as verify_image
    from scripts.nxs_control.runtime_producer import RAW, verify_runtime

    root, directory = root.resolve(), directory.absolute()
    if directory.resolve() != directory or directory.is_relative_to(root):
        raise ControlError("runtime archive must be outside the checkout")
    if git(root, "rev-parse", "HEAD") != candidate or git(root, "status", "--porcelain"):
        raise ControlError("runtime requires clean exact candidate")
    image_hashes = verify_image(image_receipt.parent, phase, candidate, arch)
    image = load_json(image_receipt)["image"]
    commands = plan(project, image, arch)
    directory.mkdir(parents=False, exist_ok=False)
    rows: list[dict[str, Any]] = []
    trace: dict[str, Any] = {
        "phase": phase,
        "implementation_commit": candidate,
        "architecture": arch,
        "image": image,
        "project": project,
        "scope": "RUNTIME_COMMAND_CONSISTENCY_NOT_AUTHORITY",
        "commands": rows,
    }
    with repository_worker_lease(root):
        # Only a local daemon and an unused project may be exercised.
        checks = (
            (
                ("docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"),
                "unix:///var/run/docker.sock",
            ),
            (
                ("docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project={project}"),
                "",
            ),
            (
                (
                    "docker",
                    "volume",
                    "ls",
                    "-q",
                    "--filter",
                    f"label=com.docker.compose.project={project}",
                ),
                "",
            ),
            (("docker", "ps", "-aq", "--filter", f"name=^/{project}-app$"), ""),
        )
        if os.environ.get("DOCKER_HOST"):
            raise ControlError("runtime requires local Docker daemon")
        for check_command, value in checks:
            result = run_worker_command(root, check_command, timeout=30)
            if result.returncode != 0 or result.stdout.strip() != value:
                raise ControlError("runtime project preflight blocked")
        for i, (name, command) in enumerate(commands.items()):
            attempts = 40 if name in {"health-state.json", "live.response", "ready.response"} else 1
            for attempt in range(attempts):
                result = run_worker_command(root, command, timeout=180)
                if name == "health-state.json":
                    try:
                        healthy = json.loads(result.stdout).get("Status") == "healthy"
                    except ValueError, AttributeError:
                        healthy = False
                else:
                    healthy = True
                if result.returncode == 0 and healthy:
                    break
                if attempt + 1 < attempts:
                    # Keep all polling failures; do not turn them into final PASS.
                    (directory / f"poll-{i}-{attempt}.stdout.log").write_text(result.stdout)
                    (directory / f"poll-{i}-{attempt}.stderr.log").write_text(result.stderr)
                    time.sleep(2)
            row: dict[str, Any] = {
                "name": name,
                "command": list(command),
                "exit_code": result.returncode,
            }
            for stream in ("stdout", "stderr"):
                ref = f"command-{i}.{stream}.log"
                raw = getattr(result, stream).encode()
                (directory / ref).write_bytes(raw)
                row[stream] = {"path": ref, "sha256": _sha(raw)}
            rows.append(row)
            write_json(directory / TRACE, trace)
            if result.returncode != 0 or not healthy:
                (directory / "validation.exit").write_text("1\n")
                raise ControlError(f"runtime command failed: {name}")
            for ref, raw in _derive(name, result.stdout.encode(), result.stderr.encode()).items():
                (directory / ref).write_bytes(raw)
        before = set((directory / "volumes-before.txt").read_text().splitlines())
        end = set((directory / "volumes-end.txt").read_text().splitlines())
        (directory / "missing-volumes.txt").write_text("\n".join(sorted(before - end)))
        (directory / "validation.exit").write_text("0\n")
        try:
            verify_commands(directory, phase, candidate, image, arch)
        except ControlError:
            (directory / "validation.exit").write_text("1\n")
            raise
        path = directory / "receipt.json"
        write_json(
            path,
            {
                "phase": phase,
                "implementation_commit": candidate,
                "architecture": arch,
                "image": image,
                "image_receipt_sha256": image_hashes["receipt.json"],
                "result": "PASS",
                "sha256": {name: _sha((directory / name).read_bytes()) for name in RAW},
            },
        )
        try:
            verify_runtime(directory, phase, candidate, arch, image_receipt)
        except ControlError:
            failed = load_json(path)
            failed["result"] = "FAIL"
            write_json(path, failed)
            (directory / "validation.exit").write_text("1\n")
            raise
        return path
