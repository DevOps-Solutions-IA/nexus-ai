from __future__ import annotations

import inspect
import itertools
import json
import os
import shutil
import subprocess
from collections.abc import AsyncIterator, Callable, Iterator
from pathlib import Path
from typing import Any

import httpx
import pytest
from asgi_lifespan import LifespanManager
from fastapi import HTTPException
from pydantic import BaseModel

from nexus_ai.api.dependencies import RequestMetadataDep
from nexus_ai.application import create_app
from nexus_ai.core.config import Settings, get_settings
from nexus_ai.core.errors import NotFoundError

REPO_ROOT = Path(__file__).parents[1]


@pytest.fixture
async def compliance_env(auth_client, make_auth_org, make_auth_user, login_helper):
    import uuid
    from types import SimpleNamespace

    from nexus_ai.compliance.service import ComplianceService
    from nexus_ai.domain.auth.entities import Principal
    from nexus_ai.domain.customers.repository import CustomerRepository

    organization = await make_auth_org()
    email, password, _user = await make_auth_user(organization=organization)
    tokens = await login_helper(email, password)
    resources = auth_client.nexus_app.state.lifespan.resources
    claims = resources.token_service.verify_access_token(tokens["access_token"])
    principal = Principal(
        user_id=claims.subject,
        session_id=claims.session_id,
        organization_id=claims.organization_id,
        token_id=claims.jti,
        issued_at=claims.issued_at,
        expires_at=claims.expires_at,
    )
    async with resources.database.tenant_transaction(organization.id) as tenant:
        customer = await CustomerRepository(tenant).insert(
            customer_id=uuid.uuid7(),
            display_name="Compliance subject",
            preferred_locale="en",
        )
    return SimpleNamespace(
        organization=organization,
        principal=principal,
        customer=customer,
        resources=resources,
        database=resources.database,
        client=auth_client,
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        service=ComplianceService(
            resources.database,
            resources.event_platform.publisher,
            service_name=resources.settings.service_name,
        ),
    )


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


_TEST_ENV = {
    "NXS_ENVIRONMENT": "test",
    "NXS_DATABASE__REQUIRED": "false",
    "NXS_CACHE__REQUIRED": "false",
    "NXS_MESSAGING__REQUIRED": "false",
    "NXS_LOGGING__FORMAT": "json",
    "NXS_AUTH__ALLOW_EPHEMERAL_SIGNING_KEY": "true",
    "NXS_AUTH__RATE_LIMIT_BACKEND": "local",
    # A fixed, deterministic OTP pepper for the whole test run (a real >= 32-char
    # secret, valid in every environment — the hardened startup check is satisfied).
    "NXS_OTP__PEPPER": "test-otp-pepper-0123456789abcdef0123456789abcdef",
}


@pytest.fixture(autouse=True)
def _clean_settings_cache() -> Iterator[None]:
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def test_env(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    def _apply(**overrides: str) -> None:
        for key in list(os.environ):
            if key.startswith("NXS_"):
                monkeypatch.delenv(key, raising=False)
        for key, value in {**_TEST_ENV, **overrides}.items():
            monkeypatch.setenv(key, value)

    return _apply


@pytest.fixture
def build_settings(test_env: Callable[..., None]) -> Callable[..., Settings]:
    def _build(**overrides: str) -> Settings:
        test_env(**overrides)
        return Settings()

    return _build


@pytest.fixture
async def app_client(
    build_settings: Callable[..., Settings],
) -> AsyncIterator[httpx.AsyncClient]:
    settings = build_settings()
    app = create_app(settings)
    async with LifespanManager(app) as manager:
        transport = httpx.ASGITransport(app=manager.app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://nexus.test") as client:
            yield client


@pytest.fixture
def make_client(build_settings: Callable[..., Settings]):
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def _make(
        *, routes: Callable[[Any], None] | None = None, **overrides: str
    ) -> AsyncIterator[httpx.AsyncClient]:
        settings = build_settings(**overrides)
        app = create_app(settings)
        if routes is not None:
            routes(app)
        async with LifespanManager(app) as manager:
            transport = httpx.ASGITransport(app=manager.app, raise_app_exceptions=False)
            async with httpx.AsyncClient(
                transport=transport, base_url="http://nexus.test"
            ) as client:
                client.nexus_app = app  # type: ignore[attr-defined]
                client.nexus_settings = settings  # type: ignore[attr-defined]
                yield client

    return _make


_PG_HOST = os.environ.get("NXS_IT_PG_HOSTPORT", "127.0.0.1:15432")
RUNTIME_DSN = os.environ.get(
    "NXS_IT_RUNTIME_DSN",
    f"postgresql+asyncpg://nexus_runtime:local-runtime-only@{_PG_HOST}/nexus_local",
)
MIGRATION_DSN = os.environ.get(
    "NXS_IT_MIGRATION_DSN",
    f"postgresql+asyncpg://nexus_migration:local-migration-only@{_PG_HOST}/nexus_local",
)
SUPERUSER_DSN = os.environ.get(
    "NXS_IT_SUPERUSER_DSN",
    f"postgresql://nexus_local:local-development-only@{_PG_HOST}/nexus_local",
)

_IT_DEFAULTS = {
    "NXS_ENVIRONMENT": "test",
    "NXS_LOGGING__FORMAT": "json",
    "NXS_DATABASE__REQUIRED": "true",
    "NXS_CACHE__REQUIRED": "true",
    "NXS_MESSAGING__REQUIRED": "true",
    "NXS_DATABASE__DSN": RUNTIME_DSN,
    "NXS_DATABASE__MIGRATION_DSN": MIGRATION_DSN,
    "NXS_CACHE__URL": os.environ.get("NXS_IT_CACHE_URL", "redis://127.0.0.1:16379/0"),
    "NXS_MESSAGING__URL": os.environ.get("NXS_IT_MESSAGING_URL", "nats://127.0.0.1:14222"),
    "NXS_HEALTH__CACHE_TTL_SECONDS": "0",
    "NXS_TENANCY__HEADER_RESOLVER_ENABLED": "true",
}


@pytest.fixture
def integration_env(test_env: Callable[..., None]) -> Callable[..., Settings]:
    def _build(**overrides: str) -> Settings:
        test_env(**{**_IT_DEFAULTS, **overrides})
        return Settings()

    return _build


@pytest.fixture
async def integration_client(
    integration_env: Callable[..., Settings],
) -> AsyncIterator[httpx.AsyncClient]:
    settings = integration_env()
    app = create_app(settings)
    async with LifespanManager(app) as manager:
        transport = httpx.ASGITransport(app=manager.app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://nexus.test") as client:
            client.nexus_app = app  # type: ignore[attr-defined]
            yield client


@pytest.fixture
def add_boom_route() -> Callable[[Any], None]:
    def _add(app: Any) -> None:
        @app.get("/_diagnostics/boom")
        async def _boom() -> None:  # pragma: no cover - body never returns
            raise RuntimeError("connect failed postgresql://u:hunter2@10.0.0.9:5432/nx")

    return _add


class DiagBody(BaseModel):
    name: str
    count: int


async def _diag_echo(body: DiagBody) -> dict[str, object]:
    return {"name": body.name, "count": body.count}


async def _diag_nxs_error() -> None:
    raise NotFoundError("The requested diagnostic resource is absent.")


async def _diag_teapot() -> None:
    raise HTTPException(status_code=418, detail="I am a teapot")


async def _diag_meta(meta: RequestMetadataDep) -> dict[str, object]:
    return meta.model_dump()


@pytest.fixture
def add_diag_routes() -> Callable[[Any], None]:
    def _add(app: Any) -> None:
        app.post("/_diagnostics/echo")(_diag_echo)
        app.get("/_diagnostics/nxs-error")(_diag_nxs_error)
        app.get("/_diagnostics/teapot")(_diag_teapot)
        app.get("/_diagnostics/meta")(_diag_meta)

    return _add


_GIT_ENV = {
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_AUTHOR_NAME": "nxs-test",
    "GIT_AUTHOR_EMAIL": "nxs-test@example.com",
    "GIT_COMMITTER_NAME": "nxs-test",
    "GIT_COMMITTER_EMAIL": "nxs-test@example.com",
}


def _git(repo: Path, *args: str) -> str:
    completed = subprocess.run(  # noqa: S603
        ["git", *args],  # noqa: S607
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", **_GIT_ENV},
    )
    return completed.stdout.strip()


def _write(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


_BASELINE_SHA = "0" * 40


def normalize_nxs_baseline(nxs: Path) -> None:
    """Reset a copied .nxs tree to the deterministic 'P00 READY / P01 PLANNED' baseline.

    The live repository state advances as NXS-P01 is built; tests need a fixed start point.
    """
    registry = _read(nxs / "phase-registry.json")
    for phase in registry["phases"]:
        if phase["id"] == "NXS-P00":
            phase["status"], phase["decision"] = "READY", "GO"
        else:
            phase["status"], phase["decision"] = "PLANNED", "PENDING"
    _write(nxs / "phase-registry.json", registry)

    state = _read(nxs / "project-state.json")
    state["current_phase"] = {
        "id": "NXS-P00",
        "status": "READY",
        "decision": "GO",
        "branch": "feat/nxs-p00-engineering-control-system",
        "implementation_commit": _BASELINE_SHA,
        "closure_commit": None,
    }
    state["active_phase"] = None
    state["completed_phases"] = ["NXS-P00"]
    state["blocked_phases"] = []
    state["next_allowed_execution"] = {"phase": "NXS-P01", "condition": "DEPENDENCIES_READY"}
    _write(nxs / "project-state.json", state)

    _write(
        nxs / "execution-lock.json",
        {
            "schema_version": "1.0.0",
            "state": "RELEASED",
            "phase": None,
            "branch": None,
            "actor": None,
            "started_at": None,
            "expires_at": None,
            "repository_commit": None,
        },
    )

    requirements = _read(nxs / "requirements.json")
    for requirement in requirements["requirements"]:
        if requirement["target_phase"] != "NXS-P00":
            requirement["status"] = "PLANNED"
            requirement["implementation_evidence"] = []
            requirement["validation_evidence"] = []
    _write(nxs / "requirements.json", requirements)

    readiness = _read(nxs / "readiness.json")
    readiness["phases"] = [p for p in readiness["phases"] if p["phase"] == "NXS-P00"]
    if not readiness["phases"]:
        readiness["phases"] = [
            {
                "phase": "NXS-P00",
                "branch": "feat/nxs-p00-engineering-control-system",
                "implementation_commit": _BASELINE_SHA,
                "closure_reference": None,
                "requirements": [],
                "gates": {"tests": "PASS"},
                "evidence": ["evidence.json"],
                "test_count": 1,
                "security_status": "PASS",
                "regression_status": "PASS",
                "decision": "GO",
                "status": "READY",
                "timestamp": "2026-09-06T00:00:00Z",
            }
        ]
    _write(nxs / "readiness.json", readiness)

    for manifest_path in (nxs / "phases").glob("NXS-P*.json"):
        if manifest_path.stem == "NXS-P00":
            continue
        manifest = _read(manifest_path)
        manifest["status"], manifest["decision"] = "PLANNED", "PENDING"
        manifest["implementation_commit"] = None
        manifest["closure_commit"] = None
        manifest["evidence"] = []
        manifest["timestamps"] = {"started_at": None, "closed_at": None}
        _write(manifest_path, manifest)

    for evidence_dir in (nxs / "evidence").glob("NXS-P*"):
        if evidence_dir.name != "NXS-P00":
            shutil.rmtree(evidence_dir)


@pytest.fixture
def lifecycle_repo(tmp_path: Path) -> Iterator[Path]:
    """A throwaway Git repository seeded with the real .nxs control state at P00 READY/GO."""
    repo = tmp_path / "repo"
    repo.mkdir()
    shutil.copytree(REPO_ROOT / ".nxs", repo / ".nxs")
    normalize_nxs_baseline(repo / ".nxs")
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "seed control state")
    _git(repo, "checkout", "-q", "-b", "feat/nxs-p01-backend-core")
    yield repo


@pytest.fixture
def checkout(lifecycle_repo: Path) -> Callable[[str], None]:
    def _checkout(branch: str) -> None:
        try:
            _git(lifecycle_repo, "checkout", "-q", branch)
        except subprocess.CalledProcessError:
            _git(lifecycle_repo, "checkout", "-q", "-b", branch)

    return _checkout


def _seed_synthetic_runtime(directory, base, container_refs):
    """Fixture-only generation, never invoked by production producers."""
    import hashlib
    import json

    from scripts.nxs_control.core import load_json, write_json
    from scripts.nxs_control.runtime_producer import RAW, RECEIPT

    refs = {}
    for arch, image_ref in container_refs.items():
        image_path = directory / image_ref
        image = load_json(image_path)["image"]
        prefix = f"runs/runtime-{arch}-synthetic"
        runtime = directory / prefix
        runtime.mkdir(parents=True, exist_ok=True)
        values = {
            "bootstrap.log": "NXS DB BOOTSTRAP: OK",
            "upgrade.log": "SYNTHETIC migration log",
            "alembic-check.log": "No new upgrade operations detected.",
            "schema.log": json.dumps({"violations": []}),
            "health-state.json": json.dumps(
                {"Status": "healthy", "FailingStreak": 0, "Log": [{"ExitCode": 0}]}
            ),
            "live.code": "200\n",
            "live.json": json.dumps({"status": "alive"}),
            "ready.code": "200\n",
            "ready.json": json.dumps(
                {
                    "status": "READY",
                    "dependencies": [
                        {"name": name, "required": True, "status": "UP"}
                        for name in ("postgresql", "valkey", "nats", "event_platform")
                    ],
                }
            ),
            "app.log": "Application shutdown complete\nApplication shutdown complete",
            "app-state.json": json.dumps(
                {"Status": "exited", "Running": False, "OOMKilled": False, "ExitCode": 0}
            ),
            "runtime-identity.txt": f"{image} 65532:65532",
            "validation.exit": "0",
            "volumes-before.txt": "existing\n",
            "volumes-start.txt": "existing\nnew\n",
            "volumes-end.txt": "existing\nnew\n",
            "missing-volumes.txt": "",
            "head.sha": base["implementation_commit"],
            "post-status.txt": "",
        }
        assert set(values) == set(RAW)
        for name, value in values.items():
            (runtime / name).write_text(value)
        write_json(
            runtime / "receipt.json",
            {
                **base,
                "architecture": arch,
                "image": image,
                "image_receipt_sha256": hashlib.sha256(image_path.read_bytes()).hexdigest(),
                "sha256": {
                    name: hashlib.sha256((runtime / name).read_bytes()).hexdigest() for name in RAW
                },
            },
        )
        from scripts.nxs_control.runtime_commands import TRACE, plan

        project = f"nxs-runtime-synthetic-{arch}"
        rows = []
        for i, (name, command) in enumerate(plan(project, image, arch).items()):
            if name in {"live.response", "ready.response"}:
                label = name.split(".")[0]
                stdout = (runtime / f"{label}.code").read_text() + (
                    runtime / f"{label}.json"
                ).read_text()
            elif name in values:
                stdout = values[name]
            else:
                if name in {"container.id", "container-inspect-id.txt"}:
                    stdout = "a" * 64 + "\n"
                elif name == "head-after.sha":
                    stdout = base["implementation_commit"] + "\n"
                else:
                    stdout = "SYNTHETIC_TEST_FIXTURE\n"
                (runtime / name).write_text(stdout)
            row = {"name": name, "command": list(command), "exit_code": 0}
            for stream, content in (("stdout", stdout), ("stderr", "")):
                ref = f"command-{i}.{stream}.log"
                (runtime / ref).write_text(content)
                row[stream] = {"path": ref, "sha256": hashlib.sha256(content.encode()).hexdigest()}
            rows.append(row)
        write_json(
            runtime / TRACE,
            {
                "phase": base["phase"],
                "implementation_commit": base["implementation_commit"],
                "architecture": arch,
                "image": image,
                "project": project,
                "scope": "RUNTIME_COMMAND_CONSISTENCY_NOT_AUTHORITY",
                "commands": rows,
            },
        )
        refs[arch] = f"{prefix}/receipt.json"
    write_json(directory / RECEIPT, {**base, "architectures": refs})


@pytest.fixture
def seed_evidence(lifecycle_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Synthetic Stage B evidence, bound to the existing implementation commit."""
    import hashlib

    from scripts.nxs_control.evidence_integrity import RECEIPT, assemble_matrix, seal
    from scripts.nxs_control.family_assessments import FAMILIES, reconcile_families
    from scripts.nxs_control.operational_producers import COMMANDS as OPS_COMMANDS
    from scripts.nxs_control.operational_producers import RECEIPT as OPS_RECEIPT
    from scripts.nxs_control.producer_binding import local_gate_sources
    from scripts.nxs_control.regression_producer import collection_command, verify_regression
    from scripts.nxs_gate.__main__ import COMMANDS

    # Explicit test-only authority double; production has no offline bypass.
    monkeypatch.setattr("scripts.nxs_close.__main__.require_github_authority", lambda *_: None)

    def _seed(phase_id: str, *, passed: int = 42) -> None:
        directory = lifecycle_repo / ".nxs/evidence" / phase_id
        directory.mkdir(parents=True, exist_ok=True)
        candidate = _git(lifecycle_repo, "rev-parse", "HEAD")
        mandatory = _read(lifecycle_repo / f".nxs/phases/{phase_id}.json")["mandatory_gates"]
        base = {
            "schema_version": "1.0.0",
            "phase": phase_id,
            "result": "PASS",
            "implementation_commit": candidate,
            "provenance": "SYNTHETIC_TEST_FIXTURE",
        }
        prefix = "runs/gate-synthetic"
        run = directory / prefix
        run.mkdir(parents=True, exist_ok=True)
        xml = run / "pytest.xml"
        coverage = run / "coverage.json"
        capture = run / "test-family-capture.json"
        details = {}
        for name, command in COMMANDS:
            if name == "tests":
                command = (
                    *command,
                    "-p",
                    "scripts.nxs_control.pytest_family_capture",
                    f"--nxs-family-report={capture}",
                    f"--junitxml={xml}",
                    f"--cov-report=json:{coverage}",
                )
            logs = {}
            for stream in ("stdout", "stderr"):
                log = run / f"{name}.{stream}.log"
                log.write_text("SYNTHETIC_TEST_FIXTURE")
                logs[stream] = {
                    "path": str(log.relative_to(directory)),
                    "sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
                }
            details[name] = {"command": list(command), "exit_code": 0, "logs": logs}
        _write(
            directory / "quality-gates.json",
            {
                **base,
                "gates": dict.fromkeys(details, "PASS"),
                "details": details,
            },
        )
        ops_prefix = "runs/operational-synthetic"
        (directory / ops_prefix).mkdir(parents=True, exist_ok=True)
        ops_outputs = {
            "documentation": ["NXS_DOC_STATUS=PASS"],
            "agent_handoff": ["1 passed in 0.03s"],
            "toolchain_consistency": ["", "Python 3.14.5", "uv 0.11.32"],
        }
        ops_entries = {}
        for gate, commands in OPS_COMMANDS.items():
            rows = []
            for i, command in enumerate(commands):
                logs = {}
                for stream in ("stdout", "stderr"):
                    name = f"{ops_prefix}/{gate}-{i}.{stream}.log"
                    raw = ops_outputs[gate][i].encode() if stream == "stdout" else b""
                    (directory / name).write_bytes(raw)
                    logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
                rows.append({"command": list(command), "exit_code": 0, "logs": logs})
            ops_entries[gate] = {"result": "PASS", "commands": rows}
        _write(
            directory / OPS_RECEIPT,
            {
                **base,
                "run_prefix": ops_prefix,
                "assessments": ops_entries,
            },
        )
        gate_sources = local_gate_sources(prefix) | {
            gate: f"{OPS_RECEIPT}#assessments.{gate}" for gate in OPS_COMMANDS
        }
        from scripts.nxs_control.secret_producer import (
            MODULE,
            MODULE_SUM,
            VERSION,
            _commands,
        )
        from scripts.nxs_control.secret_producer import (
            RECEIPT as SECRET_RECEIPT,
        )

        secret_prefix = "runs/secret-synthetic"
        (directory / secret_prefix).mkdir(parents=True, exist_ok=True)
        secret_binary = "/test/bin/gitleaks"
        secret_outputs = [
            (f"mod\t{MODULE}\t{VERSION}\t{MODULE_SUM}", ""),
            ("8.28.0", ""),
            ("1", ""),
            (f"commit:{candidate}\nfile.txt\n", ""),
            ("", "INF 1 commits scanned.\nINF no leaks found"),
        ]
        secret_rows = []
        for i, (command, pair) in enumerate(
            zip(_commands(secret_binary), secret_outputs, strict=True)
        ):
            logs = {}
            for stream, value in zip(("stdout", "stderr"), pair, strict=True):
                name = f"{secret_prefix}/{i}.{stream}.log"
                raw = value.encode()
                (directory / name).write_bytes(raw)
                logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
            secret_rows.append({"command": list(command), "exit_code": 0, "logs": logs})
        _write(
            directory / SECRET_RECEIPT,
            {
                **base,
                "run_prefix": secret_prefix,
                "binary": secret_binary,
                "binary_sha256": "b" * 64,
                "commands": secret_rows,
            },
        )
        gate_sources["secret_scan"] = SECRET_RECEIPT
        gate_sources["regression"] = f"{prefix}/regression-verification.json"
        from scripts.nxs_control.governance_prerequisites import (
            RECEIPT as GOV_RECEIPT,
        )
        from scripts.nxs_control.governance_prerequisites import (
            REQUIRED_CASES,
            build_receipt,
            governance_sources,
        )

        gate_sources.update(governance_sources(prefix))
        from scripts.nxs_control.container_producer import (
            GATES as CONTAINER_GATES,
        )
        from scripts.nxs_control.container_producer import (
            MACHINES,
            MULTIARCH_RECEIPT,
        )
        from scripts.nxs_control.container_producer import (
            _commands as container_commands,
        )
        from scripts.nxs_control.container_producer import (
            _identity as container_identity,
        )

        container_refs = {}
        for arch, machine in MACHINES.items():
            container_prefix = f"runs/container-{arch}-synthetic"
            container_directory = directory / container_prefix
            container_directory.mkdir(parents=True, exist_ok=True)
            image = "sha256:" + ("a" if arch == "amd64" else "b") * 64
            tag = container_identity(candidate, arch, "synthetic")
            container_outputs = [
                "SYNTHETIC_BUILD",
                json.dumps(
                    {
                        "Id": image,
                        "Architecture": arch,
                        "Os": "linux",
                        "Config": {"User": "65532:65532"},
                    }
                ),
                f"{machine} 65532 65532",
                json.dumps(
                    {
                        "Metadata": {"ImageID": image},
                        "ArtifactType": "container_image",
                        "Results": [
                            {"Class": "os-pkgs", "Type": "wolfi"},
                            {"Class": "lang-pkgs", "Type": "python-pkg"},
                        ],
                    }
                ),
            ]
            container_rows = []
            for i, (command, output) in enumerate(
                zip(container_commands(tag, arch, image), container_outputs, strict=True)
            ):
                logs = {}
                for stream in ("stdout", "stderr"):
                    name = f"{i}.{stream}.log"
                    raw = output.encode() if stream == "stdout" else b""
                    (container_directory / name).write_bytes(raw)
                    logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
                container_rows.append({"command": list(command), "exit_code": 0, "logs": logs})
            _write(
                container_directory / "receipt.json",
                {
                    **base,
                    "architecture": arch,
                    "run_id": "synthetic",
                    "image": image,
                    "tag": tag,
                    "commands": container_rows,
                },
            )
            container_refs[arch] = f"{container_prefix}/receipt.json"
        _write(directory / MULTIARCH_RECEIPT, {**base, "architectures": container_refs})
        gate_sources.update(dict.fromkeys(CONTAINER_GATES, MULTIARCH_RECEIPT))
        from scripts.nxs_control.runtime_producer import GATES as RUNTIME_GATES
        from scripts.nxs_control.runtime_producer import RECEIPT as RUNTIME_RECEIPT

        _seed_synthetic_runtime(directory, base, container_refs)
        gate_sources.update(dict.fromkeys(RUNTIME_GATES, RUNTIME_RECEIPT))
        from scripts.nxs_control.clean_room_producer import RECEIPT as CLEAN_RECEIPT
        from scripts.nxs_control.github_ci_producer import RECEIPT as CI_RECEIPT

        gate_sources.update({"clean_room": CLEAN_RECEIPT, "github_ci": CI_RECEIPT})
        assessment = {
            **base,
            "assessments": {
                key: {
                    "result": "PASS",
                    "evidence_sources": [gate_sources.get(key, "quality-gates.json")],
                }
                for key in mandatory
            },
        }
        _write(directory / "gate-assessments.json", assessment)
        _write(
            directory / "quality-matrix.json",
            assemble_matrix(phase_id, candidate, mandatory, assessment),
        )
        _write(
            directory / "tests.json",
            {
                **base,
                "passed": passed,
                "failed": 0,
                "errors": 0,
                "skipped": 0,
                "exit_code": 0,
                "coverage_percent": 91.0,
                "artifacts": [f"{prefix}/pytest.xml", f"{prefix}/coverage.json"],
            },
        )

        prefixes = list(FAMILIES.values())
        nodes = sorted({node for required in REQUIRED_CASES.values() for node in required})
        nodes.extend(
            f"{prefixes[i % len(prefixes)]}test_fixture.py::test_{i}"
            for i in range(passed - len(nodes))
        )
        assert len(nodes) == passed
        cases = []
        for node in nodes:
            path, name = node.split("::")
            classname = path.removesuffix(".py").replace("/", ".")
            cases.append(f'<testcase classname="{classname}" name="{name}"/>')
        xml.write_text(
            f'<testsuite tests="{passed}" failures="0" errors="0" skipped="0">'
            + "".join(cases)
            + "</testsuite>",
            encoding="utf-8",
        )
        _write(
            coverage,
            {
                "meta": {"branch_coverage": True},
                "totals": {
                    "covered_lines": 90,
                    "num_statements": 99,
                    "covered_branches": 1,
                    "num_branches": 1,
                    "percent_covered": 91.0,
                },
            },
        )
        _write(
            capture,
            {
                "collected": nodes,
                "deselected": [],
                "collection_errors": [],
                "exit_code": 0,
                "reports": [
                    {"nodeid": node, "when": stage, "outcome": "passed", "xfail": False}
                    for node in nodes
                    for stage in ("setup", "call", "teardown")
                ],
            },
        )
        _write(
            run / "test-family-assessments.json",
            {
                **reconcile_families(capture, xml),
                "phase": phase_id,
                "implementation_commit": candidate,
                "scope": "TEST_FAMILY_EXECUTION_NOT_CLOSURE",
            },
        )
        _write(run / GOV_RECEIPT, build_receipt(directory, prefix, phase_id, candidate))
        collection = run / "collection.json"
        _write(collection, {**_read(capture), "reports": []})
        collection_logs = {}
        for stream in ("stdout", "stderr"):
            name = f"{prefix}/collection.{stream}.log"
            raw = b"SYNTHETIC_TEST_FIXTURE"
            (directory / name).write_bytes(raw)
            collection_logs[stream] = {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}
        _write(
            run / "regression-verification.json",
            {
                **verify_regression(collection, capture, xml, coverage),
                "phase": phase_id,
                "implementation_commit": candidate,
                "collection_command": {
                    "command": list(collection_command(collection)),
                    "exit_code": 0,
                    "logs": collection_logs,
                },
            },
        )
        for name in ("quality-gates.json", "tests.json"):
            (run / name).write_bytes((directory / name).read_bytes())
        _write(
            directory / "github-exact-head.json",
            {"phase": phase_id, "candidate_sha": candidate, "pr": 1},
        )
        _seed_external_contracts(directory, phase_id, candidate, prefix)
        _write(directory / RECEIPT, seal(directory, phase_id, candidate))

    return _seed


@pytest.fixture
def git_head(lifecycle_repo: Path) -> Callable[[], str]:
    def _head() -> str:
        return _git(lifecycle_repo, "rev-parse", "HEAD")

    return _head


@pytest.fixture
def commit_all(lifecycle_repo: Path) -> Callable[[str], str]:
    def _commit(message: str) -> str:
        _git(lifecycle_repo, "add", "-A")
        _git(lifecycle_repo, "commit", "-q", "-m", message)
        return _git(lifecycle_repo, "rev-parse", "HEAD")

    return _commit


# --- Tenancy integration fixtures (NXS-P02) ---


def _run_async(coro: Any) -> Any:
    import asyncio

    return asyncio.run(coro)


@pytest.fixture(scope="session")
def migrated_database() -> str:
    """Bootstrap the DB roles and run migrations once per test session (runs as migration role)."""
    from scripts.nxs_dbadmin.__main__ import _bootstrap

    _run_async(_bootstrap(SUPERUSER_DSN))
    from alembic import command
    from alembic.config import Config

    os.environ["NXS_ENVIRONMENT"] = "test"
    os.environ["NXS_DATABASE__DSN"] = RUNTIME_DSN
    os.environ["NXS_DATABASE__MIGRATION_DSN"] = MIGRATION_DSN
    config = Config(str(REPO_ROOT / "alembic.ini"))
    command.upgrade(config, "head")
    return MIGRATION_DSN


@pytest.fixture
async def tenant_database(
    migrated_database: str, integration_env: Callable[..., Settings]
) -> AsyncIterator[Any]:
    from nexus_ai.infrastructure.database import Database

    settings = integration_env()
    database = Database(settings.database, context_setting=settings.tenancy.context_setting_name)
    await database.connect()
    try:
        yield database
    finally:
        await database.disconnect()


@pytest.fixture
async def pool1_database(
    migrated_database: str, integration_env: Callable[..., Settings]
) -> AsyncIterator[Any]:
    from nexus_ai.infrastructure.database import Database

    settings = integration_env(NXS_DATABASE__POOL_SIZE="1", NXS_DATABASE__MAX_OVERFLOW="0")
    database = Database(settings.database, context_setting=settings.tenancy.context_setting_name)
    await database.connect()
    try:
        yield database
    finally:
        await database.disconnect()


@pytest.fixture
async def organization_service(tenant_database: Any) -> Any:
    from nexus_ai.domain.organizations.service import OrganizationService

    return OrganizationService(tenant_database)


@pytest.fixture
async def make_organization(organization_service: Any) -> Callable[..., Any]:
    counter = {"n": 0}

    async def _make(*, activate: bool = True, key: str | None = None) -> Any:
        from nexus_ai.domain.organizations.entities import OrganizationDraft
        from nexus_ai.domain.organizations.status import OrganizationStatus

        counter["n"] += 1
        suffix = f"{counter['n']:04d}-{uuid_hex()}"
        draft = OrganizationDraft(
            organization_key=key or f"synthetic-org-{suffix}",
            display_name=f"Synthetic Org {counter['n']}",
            legal_name=f"Synthetic Org {counter['n']} S.A.",
            country_code="cr",
            timezone="America/Costa_Rica",
        )
        organization = await organization_service.create_core_record(draft)
        if activate:
            organization = await organization_service.transition(
                organization.id, OrganizationStatus.ACTIVE
            )
        return organization

    return _make


def uuid_hex() -> str:
    import uuid

    return uuid.uuid4().hex[:8]


@pytest.fixture
async def raw_runtime_connection() -> AsyncIterator[Any]:
    import asyncpg

    connection = await asyncpg.connect(
        RUNTIME_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        yield connection
    finally:
        await connection.close()


@pytest.fixture
async def tenant_header_client(
    migrated_database: str, integration_env: Callable[..., Settings]
) -> AsyncIterator[httpx.AsyncClient]:
    settings = integration_env()
    app = create_app(settings)
    async with LifespanManager(app) as manager:
        transport = httpx.ASGITransport(app=manager.app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://nexus.test") as client:
            client.nexus_app = app  # type: ignore[attr-defined]
            client.nexus_settings = settings  # type: ignore[attr-defined]
            yield client


@pytest.fixture
async def auth_client(
    migrated_database: str, integration_env: Callable[..., Settings]
) -> AsyncIterator[httpx.AsyncClient]:
    """A full app whose tenant scope resolves ONLY from bearer tokens (NXS-P03)."""
    settings = integration_env(NXS_TENANCY__HEADER_RESOLVER_ENABLED="false")
    app = create_app(settings)
    async with LifespanManager(app) as manager:
        transport = httpx.ASGITransport(app=manager.app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://nexus.test") as client:
            client.nexus_app = app  # type: ignore[attr-defined]
            client.nexus_settings = settings  # type: ignore[attr-defined]
            yield client


def _auth_resources(client: httpx.AsyncClient) -> Any:
    return client.nexus_app.state.lifespan.resources  # type: ignore[attr-defined]


@pytest.fixture
def make_auth_org(auth_client: httpx.AsyncClient) -> Callable[..., Any]:
    from nexus_ai.domain.organizations.entities import OrganizationDraft
    from nexus_ai.domain.organizations.status import OrganizationStatus

    counter = {"n": 0}

    async def _make(*, activate: bool = True, key: str | None = None) -> Any:
        resources = _auth_resources(auth_client)
        counter["n"] += 1
        draft = OrganizationDraft(
            organization_key=key or f"auth-org-{counter['n']:04d}-{uuid_hex()}",
            display_name=f"Auth Org {counter['n']}",
            legal_name=f"Auth Org {counter['n']} S.A.",
            country_code="cr",
            timezone="America/Costa_Rica",
        )
        organization = await resources.organizations.create_core_record(draft)
        if activate:
            organization = await resources.organizations.transition(
                organization.id, OrganizationStatus.ACTIVE
            )
        return organization

    return _make


@pytest.fixture
def make_auth_user(auth_client: httpx.AsyncClient) -> Callable[..., Any]:
    """Register a user; optionally create an org and attach them with a role."""
    from nexus_ai.domain.auth.entities import RegistrationDraft
    from nexus_ai.domain.auth.rbac import RoleKey

    counter = {"n": 0}

    async def _make(
        *,
        password: str = "correct-horse-battery-staple",  # noqa: S107 - test fixture default
        email: str | None = None,
        organization: Any | None = None,
        role: RoleKey | None = RoleKey.ORG_OWNER,
        email_verified: bool = False,
    ) -> tuple[str, str, Any]:
        resources = _auth_resources(auth_client)
        counter["n"] += 1
        normalized = email or f"user-{counter['n']:04d}-{uuid_hex()}@example.com"
        registered = await resources.auth.register_user(
            RegistrationDraft(
                email=normalized,
                password=password,
                display_name=f"User {counter['n']}",
            ),
            verify_email=email_verified,
        )
        if organization is not None and role is not None:
            await resources.memberships.create(
                actor=None,
                organization_id=organization.id,
                user_id=registered.id,
                role=role,
            )
        return normalized, password, registered

    return _make


@pytest.fixture
def login_helper(auth_client: httpx.AsyncClient) -> Callable[..., Any]:
    async def _login(
        email: str, password: str, organization_id: Any | None = None
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"email": email, "password": password}
        if organization_id is not None:
            payload["organization_id"] = str(organization_id)
        response = await auth_client.post("/api/v1/auth/login", json=payload)
        assert response.status_code == 200, response.text
        return response.json()

    return _login


# --- Data and event platform fixtures (NXS-P04) ---


@pytest.fixture
async def nats_messaging(integration_env: Callable[..., Settings]) -> AsyncIterator[Any]:
    from nexus_ai.infrastructure.messaging import Messaging

    settings = integration_env()
    messaging = Messaging(settings.messaging)
    await messaging.connect()
    try:
        yield messaging
    finally:
        await messaging.disconnect()


@pytest.fixture
async def jetstream_reset(nats_messaging: Any) -> Any:
    """Delete the NXS event streams so each test starts from an empty topology."""

    import contextlib

    async def _reset() -> None:
        js = nats_messaging.jetstream()
        for name in ("NXS_EVENTS", "NXS_EVENTS_DLQ"):
            with contextlib.suppress(Exception):
                await js.delete_stream(name)

    await _reset()
    return _reset


@pytest.fixture
async def truncate_event_tables() -> Callable[..., Any]:
    """Truncate the P04 event tables (needs the migration role — runtime has no DELETE)."""
    import asyncpg

    async def _truncate() -> None:
        connection = await asyncpg.connect(
            MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
        )
        try:
            await connection.execute("TRUNCATE event_outbox, event_dead_letters, consumer_receipts")
        finally:
            await connection.close()

    await _truncate()
    return _truncate


@pytest.fixture
async def event_platform(
    tenant_database: Any,
    nats_messaging: Any,
    jetstream_reset: Any,
    truncate_event_tables: Any,
    integration_env: Callable[..., Settings],
) -> AsyncIterator[Any]:
    """An EventPlatform with the background relay OFF so tests drive it deterministically."""
    from nexus_ai.events.service import EventPlatform

    settings = integration_env(
        NXS_EVENTS__PUBLISHER_ENABLED="false",
        NXS_EVENTS__CONSUMERS_ENABLED="false",
        NXS_EVENTS__PUBLISHER_POLL_INTERVAL_SECONDS="0.1",
        NXS_EVENTS__RETRY_BASE_DELAY_SECONDS="0.1",
        NXS_EVENTS__RETRY_MAX_DELAY_SECONDS="1",
        NXS_EVENTS__CONSUMER_ACK_WAIT_SECONDS="2",
        NXS_EVENTS__HANDLER_TIMEOUT_SECONDS="3",
    )
    platform = EventPlatform(settings, tenant_database, nats_messaging, worker_name="test-worker")
    await platform.start()
    try:
        yield platform
    finally:
        await platform.stop()


@pytest.fixture
def make_tenant_event() -> Callable[..., Any]:
    from nexus_ai.events.envelope import EventEnvelope

    def _make(organization_id: Any, *, nonce: str | None = None, **overrides: Any) -> Any:
        import uuid

        params: dict[str, Any] = {
            "event_type": "platform.tenant_probe.emitted",
            "event_version": 1,
            "aggregate_type": "platform",
            "aggregate_id": uuid.uuid4().hex,
            "producer": "nxs-test",
            "payload": {"nonce": nonce or uuid.uuid4().hex},
            "organization_id": organization_id,
        }
        params.update(overrides)
        return EventEnvelope.create(**params)

    return _make


# --- Integration Hub fixtures (NXS-P07) ---


@pytest.fixture
def mock_http_server() -> Iterator[Any]:
    """A controlled local HTTP server (127.0.0.1, ephemeral port) for outbound tests.
    NEVER the public internet."""
    import http.server
    import json as _json
    import threading

    state: dict[str, Any] = {
        "handler": lambda method, path, headers, body: (200, {"ok": True}),
        "requests": [],
    }

    class _ThreadingServer(http.server.ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    class _Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args: Any) -> None:  # silence
            return

        def _serve(self, method: str) -> None:
            length = int(self.headers.get("Content-Length", 0) or 0)
            body = self.rfile.read(length) if length else b""
            state["requests"].append(
                {"method": method, "path": self.path, "headers": dict(self.headers), "body": body}
            )
            result = state["handler"](method, self.path, dict(self.headers), body)
            status, payload = result[0], result[1]
            headers = result[2] if len(result) > 2 else {}
            raw = payload if isinstance(payload, bytes) else _json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", headers.pop("Content-Type", "application/json"))
            self.send_header("Content-Length", str(len(raw)))
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            if method != "HEAD":
                self.wfile.write(raw)

        def do_GET(self) -> None:
            self._serve("GET")

        def do_POST(self) -> None:
            self._serve("POST")

        def do_PUT(self) -> None:
            self._serve("PUT")

        def do_PATCH(self) -> None:
            self._serve("PATCH")

        def do_DELETE(self) -> None:
            self._serve("DELETE")

    server = _ThreadingServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]

    class _Control:
        base_url = f"http://127.0.0.1:{port}"

        @staticmethod
        def set_handler(fn: Callable[..., Any]) -> None:
            state["handler"] = fn

        @property
        def requests(self) -> list[dict[str, Any]]:
            return state["requests"]

    try:
        yield _Control()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.fixture
async def integration_hub(
    tenant_database: Any,
    event_platform: Any,
    truncate_event_tables: Any,
    integration_env: Callable[..., Settings],
) -> Any:
    """A fully wired Integration Hub against the real DB + event outbox, with the
    governed executor allowed to reach the local mock server only."""
    import asyncpg
    from cryptography.fernet import Fernet

    from nexus_ai.domain.integrations.repository import (
        IntegrationIdempotencyRepository,
        IntegrationSecretStore,
    )
    from nexus_ai.integrations.auth_profiles import AuthProfileApplier
    from nexus_ai.integrations.circuit import CircuitBreakerRegistry
    from nexus_ai.integrations.credentials import LocalEncryptedVault, build_fernet
    from nexus_ai.integrations.destination import DestinationPolicy
    from nexus_ai.integrations.executor import GovernedHttpExecutor
    from nexus_ai.integrations.ratelimit import OutboundRateLimiter
    from nexus_ai.integrations.registry import IntegrationRegistry
    from nexus_ai.integrations.service import IntegrationHubService
    from nexus_ai.integrations.webhooks import InboundWebhookService

    settings = integration_env()
    policy = DestinationPolicy(allow_loopback=True, resolver=lambda h, p: ["127.0.0.1"])
    vault = LocalEncryptedVault(
        IntegrationSecretStore(tenant_database), build_fernet([Fernet.generate_key().decode()])
    )
    executor = GovernedHttpExecutor(settings.integrations, policy)
    registry = IntegrationRegistry(
        settings, tenant_database, event_platform.publisher, vault, policy
    )
    service = IntegrationHubService(
        settings,
        tenant_database,
        event_platform.publisher,
        registry,
        executor,
        AuthProfileApplier(vault, policy, executor),
        CircuitBreakerRegistry(settings.integrations),
        OutboundRateLimiter(settings.integrations, _NoCache()),
        IntegrationIdempotencyRepository(tenant_database),
    )
    webhooks = InboundWebhookService(settings, tenant_database, event_platform.publisher, vault)

    async def _cleanup() -> None:
        connection = await asyncpg.connect(
            MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
        )
        try:
            await connection.execute(
                "TRUNCATE tool_definitions, tool_execution_records, tool_idempotency_records, "
                "integrations, integration_operations, integration_secrets, "
                "integration_execution_records, integration_idempotency_records, "
                "webhook_endpoints, webhook_receipts CASCADE"
            )
        finally:
            await connection.close()

    await _cleanup()

    class _Hub:
        def __init__(self) -> None:
            self.registry = registry
            self.service = service
            self.webhooks = webhooks
            self.vault = vault
            self.event_platform = event_platform
            self.database = tenant_database
            self.settings = settings

    return _Hub()


@pytest.fixture
async def tool_engine(integration_hub: Any) -> Any:
    """A fully wired Tool Engine on top of the ``integration_hub`` fixture (real DB +
    event outbox + governed Integration Hub reaching the local mock server only)."""
    from nexus_ai.domain.auth.rbac import AuthorizationService
    from nexus_ai.domain.tools.repository import ToolIdempotencyRepository
    from nexus_ai.tools.permissions import ToolPermissionGuard
    from nexus_ai.tools.registry import ToolRegistry
    from nexus_ai.tools.service import ToolEngine

    hub = integration_hub
    registry = ToolRegistry(hub.settings, hub.database, hub.event_platform.publisher, hub.registry)
    engine = ToolEngine(
        hub.settings,
        hub.database,
        hub.event_platform.publisher,
        registry,
        hub.service,
        ToolPermissionGuard(AuthorizationService(hub.database)),
        ToolIdempotencyRepository(hub.database),
    )

    class _ToolEngine:
        def __init__(self) -> None:
            self.registry = registry
            self.engine = engine
            self.hub = hub
            self.database = hub.database
            self.settings = hub.settings
            self.event_platform = hub.event_platform
            self.integrations = hub.registry
            self.mock = None

    return _ToolEngine()


class _NoCache:
    is_connected = False
    client = None


@pytest.fixture
def make_tool_principal(
    auth_client: Any, make_auth_user: Any, login_helper: Any
) -> Callable[..., Any]:
    """Return an authenticated principal with persisted live session authority."""
    from nexus_ai.domain.auth.entities import Principal
    from nexus_ai.domain.auth.rbac import RoleKey

    async def _make(organization: Any, *, role: RoleKey = RoleKey.ORG_OWNER) -> Any:
        email, password, _user = await make_auth_user(
            organization=organization, role=role, email_verified=True
        )
        tokens = await login_helper(email, password, organization.id)
        claims = _auth_resources(auth_client).token_service.verify_access_token(
            tokens["access_token"]
        )
        return Principal(
            user_id=claims.subject,
            session_id=claims.session_id,
            organization_id=claims.organization_id,
            token_id=claims.jti,
            issued_at=claims.issued_at,
            expires_at=claims.expires_at,
        )

    return _make


# --- NXS-P09 messaging channels -------------------------------------------------


class FakeMessagingTransport:
    """An in-memory :class:`MessagingTransport`. Records every request; returns a
    programmed response (or raises a programmed :class:`TransportError`)."""

    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []
        self._handler: Callable[..., Any] | None = None
        self._default = (200, {"messages": [{"id": "prov-msg-1"}], "message_id": "prov-msg-1"})

    def set_response(self, status_code: int, body: Any) -> None:
        self._default = (status_code, body)

    def set_handler(self, handler: Callable[..., Any]) -> None:
        self._handler = handler

    async def request(
        self,
        *,
        method: str,
        url: str,
        headers: Any,
        body: bytes | None,
        timeout_seconds: float | None = None,
    ) -> Any:
        import json as _json

        from nexus_ai.messaging.providers.base import TransportError, TransportResponse

        entry = {
            "method": method,
            "url": url,
            "headers": dict(headers),
            "body": body,
            "json": _json.loads(body) if body else None,
        }
        self.requests.append(entry)
        outcome = self._handler(entry) if self._handler is not None else self._default
        if inspect.isawaitable(outcome):
            outcome = await outcome
        if isinstance(outcome, TransportError):
            raise outcome
        status_code, payload = outcome
        raw = payload if isinstance(payload, bytes) else _json.dumps(payload).encode()
        return TransportResponse(status_code=status_code, headers={}, body=raw)


@pytest.fixture
async def messaging_stack(
    tenant_database: Any,
    event_platform: Any,
    truncate_event_tables: Any,
    integration_env: Callable[..., Settings],
) -> Any:
    """A fully wired messaging subsystem against the real DB + event outbox, with a fake
    provider transport (no socket) and the P06 customer / conversation services."""
    import asyncpg
    from cryptography.fernet import Fernet

    from nexus_ai.domain.customers.service import ConversationService, CustomerService
    from nexus_ai.domain.messaging.repository import MessagingSecretStore
    from nexus_ai.integrations.credentials import LocalEncryptedVault, build_fernet
    from nexus_ai.messaging.service import MessagingService
    from nexus_ai.messaging.webhooks import InboundMessagingService

    settings = integration_env()
    vault = LocalEncryptedVault(
        MessagingSecretStore(tenant_database), build_fernet([Fernet.generate_key().decode()])
    )
    transport = FakeMessagingTransport()
    customers = CustomerService(settings, tenant_database, event_platform.publisher)
    conversations = ConversationService(settings, tenant_database, event_platform.publisher)
    service = MessagingService(
        settings,
        tenant_database,
        event_platform.publisher,
        vault,
        transport,
        customers,
        conversations,
    )
    inbound = InboundMessagingService(
        settings,
        tenant_database,
        event_platform.publisher,
        vault,
        customers,
        conversations,
        service,
    )

    async def _cleanup() -> None:
        connection = await asyncpg.connect(
            MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
        )
        try:
            await connection.execute(
                "TRUNCATE otp_challenges, messaging_messages, messaging_send_idempotency, "
                "messaging_inbound_receipts, messaging_secrets, messaging_accounts, "
                "conversation_activities, conversation_participants, conversations, "
                "customer_identities, customers CASCADE"
            )
        finally:
            await connection.close()

    await _cleanup()

    class _MessagingStack:
        def __init__(self) -> None:
            self.service = service
            self.inbound = inbound
            self.transport = transport
            self.vault = vault
            self.customers = customers
            self.conversations = conversations
            self.database = tenant_database
            self.settings = settings
            self.event_platform = event_platform

    return _MessagingStack()


@pytest.fixture
async def otp_stack(messaging_stack: Any) -> Any:
    """The OTP subsystem wired against the real DB + event outbox, delivering through the
    fake-transport messaging stack (no socket)."""
    from nexus_ai.otp.service import OtpService

    stack = messaging_stack
    service = OtpService(
        stack.settings,
        stack.database,
        stack.event_platform.publisher,
        stack.service,
        stack.customers,
        stack.conversations,
    )

    _counter = itertools.count(1)

    def _unique_provider_response(_entry: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        provider_id = f"otp-prov-{next(_counter)}"
        return 200, {"messages": [{"id": provider_id}], "message_id": provider_id}

    stack.transport.set_handler(_unique_provider_response)

    class _OtpStack:
        def __init__(self) -> None:
            self.service = service
            self.messaging = stack.service
            self.transport = stack.transport
            self.database = stack.database
            self.settings = stack.settings
            self.event_platform = stack.event_platform
            self.customers = stack.customers
            self.conversations = stack.conversations

    return _OtpStack()


class FakeTelephonyTransport:
    """An in-memory telephony transport. Records every request; returns a programmed
    response, or raises a programmed :class:`TransportError`. An awaitable handler result
    is awaited (barrier tests)."""

    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []
        self._handler: Callable[..., Any] | None = None
        self._n = 0

    def set_handler(self, handler: Callable[..., Any]) -> None:
        self._handler = handler

    async def request(
        self,
        *,
        method: str,
        url: str,
        headers: Any,
        body: bytes | None,
        timeout_seconds: float | None = None,
    ) -> Any:
        from nexus_ai.telephony.providers.base import TransportError, TransportResponse

        self._n += 1
        entry = {"method": method, "url": url, "headers": dict(headers), "body": body}
        self.requests.append(entry)
        if self._handler is not None:
            outcome = self._handler(entry)
            if inspect.isawaitable(outcome):
                outcome = await outcome
        else:
            outcome = (200, {"id": f"fake-chan-{self._n}"})
        if isinstance(outcome, TransportError):
            raise outcome
        status_code, payload = outcome
        raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return TransportResponse(status_code=status_code, headers={}, body=raw)


@pytest.fixture
async def telephony_stack(
    tenant_database: Any,
    event_platform: Any,
    truncate_event_tables: Any,
    integration_env: Callable[..., Settings],
) -> Any:
    """A fully wired telephony subsystem against the real DB + event outbox with a fake
    provider transport (no socket)."""
    import asyncpg
    from cryptography.fernet import Fernet

    from nexus_ai.domain.telephony.repository import TelephonySecretStore
    from nexus_ai.integrations.credentials import LocalEncryptedVault, build_fernet
    from nexus_ai.telephony.service import TelephonyService
    from nexus_ai.telephony.webhooks import InboundTelephonyService

    settings = integration_env()
    vault = LocalEncryptedVault(
        TelephonySecretStore(tenant_database), build_fernet([Fernet.generate_key().decode()])
    )
    transport = FakeTelephonyTransport()
    service = TelephonyService(
        settings, tenant_database, event_platform.publisher, vault, transport
    )
    inbound = InboundTelephonyService(settings, tenant_database, event_platform.publisher, vault)

    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE telephony_media_sessions, telephony_call_events, telephony_calls, "
            "telephony_phone_numbers, telephony_secrets, telephony_accounts CASCADE"
        )
    finally:
        await connection.close()

    class _TelephonyStack:
        def __init__(self) -> None:
            self.service = service
            self.inbound = inbound
            self.transport = transport
            self.vault = vault
            self.database = tenant_database
            self.settings = settings
            self.event_platform = event_platform

    return _TelephonyStack()


class FakeVoiceHttpTransport:
    """An in-memory governed-HTTP stand-in for the voice provider REST leg. Records every
    request; returns a programmed response or raises a programmed ``HttpError``."""

    def __init__(self) -> None:
        self.requests: list[dict[str, Any]] = []
        self._handler: Callable[..., Any] | None = None

    def set_handler(self, handler: Callable[..., Any]) -> None:
        self._handler = handler

    async def request(
        self,
        *,
        method: str,
        url: str,
        headers: Any,
        body: bytes | None,
        timeout_seconds: float | None = None,
    ) -> Any:
        from nexus_ai.voice.providers.base import HttpError, HttpResponse

        entry = {"method": method, "url": url, "headers": dict(headers), "body": body}
        self.requests.append(entry)
        outcome = self._handler(entry) if self._handler is not None else (200, {"signed_url": None})
        if isinstance(outcome, HttpError):
            raise outcome
        status_code, payload = outcome
        raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return HttpResponse(status_code=status_code, headers={}, body=raw)


@pytest.fixture
async def voice_stack(telephony_stack: Any) -> Any:
    """The voice subsystem wired against the real DB + event outbox, composed on the
    telephony stack (real NXS-P11 calls + media sessions). The provider REST leg uses a
    fake HTTP transport; the real-time WebSocket uses a scripted fake stream transport;
    the media side is an in-memory loopback. No socket."""
    import asyncpg
    from cryptography.fernet import Fernet

    from nexus_ai.domain.voice.repository import VoiceSecretStore
    from nexus_ai.integrations.credentials import LocalEncryptedVault, build_fernet
    from nexus_ai.voice.media import LoopbackMediaChannel
    from nexus_ai.voice.service import VoiceService
    from nexus_ai.voice.transport import FakeVoiceStreamTransport
    from nexus_ai.voice.webhooks import InboundVoiceService

    stack = telephony_stack
    vault = LocalEncryptedVault(
        VoiceSecretStore(stack.database), build_fernet([Fernet.generate_key().decode()])
    )
    http = FakeVoiceHttpTransport()

    state: dict[str, Any] = {
        "frames": ['{"type": "session_started", "session_id": "prov-sess-1"}'],
        "close_after": None,
        "timeout_after": None,
        "hold": False,
        "media": None,
    }

    def _transport_factory() -> FakeVoiceStreamTransport:
        return FakeVoiceStreamTransport(
            list(state["frames"]),
            close_after=state["close_after"],
            timeout_after=state["timeout_after"],
            hold=state["hold"],
        )

    def _media_factory(plan: Any, ctx: Any) -> LoopbackMediaChannel:
        channel = state["media"] or LoopbackMediaChannel()
        state["last_media"] = channel
        return channel

    service = VoiceService(
        stack.settings,
        stack.database,
        stack.event_platform.publisher,
        vault,
        http,
        transport_factory=_transport_factory,
        media_channel_factory=_media_factory,
    )
    inbound = InboundVoiceService(
        stack.settings, stack.database, stack.event_platform.publisher, vault
    )

    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE voice_usage_records, voice_provider_events, voice_sessions, "
            "voice_profiles, voice_secrets, voice_provider_accounts CASCADE"
        )
    finally:
        await connection.close()

    class _VoiceStack:
        def __init__(self) -> None:
            self.service = service
            self.inbound = inbound
            self.http = http
            self.vault = vault
            self.database = stack.database
            self.settings = stack.settings
            self.event_platform = stack.event_platform
            self.telephony = stack.service
            self.telephony_inbound = stack.inbound
            self.telephony_transport = stack.transport
            self.script = state

    yield _VoiceStack()
    await service.shutdown()


@pytest.fixture
async def agent_stack(tool_engine: Any) -> Any:
    """The AI Agent Runtime wired against the real DB + event outbox + a real NXS-P08
    Tool Engine. The model provider is a scripted deterministic fake (no socket); the
    governed model HTTP transport is unused by the fake."""
    import asyncpg
    from cryptography.fernet import Fernet

    from nexus_ai.agents.models.fake import FakeModelProvider
    from nexus_ai.agents.service import AgentService
    from nexus_ai.domain.agents.repository import ModelSecretStore
    from nexus_ai.domain.customers.service import ConversationService, CustomerService
    from nexus_ai.integrations.credentials import LocalEncryptedVault, build_fernet
    from nexus_ai.integrations.destination import DestinationPolicy

    te = tool_engine
    customers = CustomerService(te.settings, te.database, te.event_platform.publisher)
    conversations = ConversationService(te.settings, te.database, te.event_platform.publisher)
    vault = LocalEncryptedVault(
        ModelSecretStore(te.database), build_fernet([Fernet.generate_key().decode()])
    )
    fake_provider = FakeModelProvider()

    def _factory(provider: Any) -> FakeModelProvider:
        return fake_provider

    class _NoHttp:
        async def request(self, **kwargs: Any) -> Any:  # pragma: no cover - fake never calls
            raise AssertionError("the fake model provider must not use the HTTP transport")

    service = AgentService(
        te.settings,
        te.database,
        te.event_platform.publisher,
        vault,
        te.engine,
        te.registry,
        _NoHttp(),
        destination_policy=DestinationPolicy(
            allow_loopback=True, resolver=lambda h, p: ["127.0.0.1"]
        ),
        model_provider_factory=_factory,
    )

    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE ai_model_usage, ai_agent_tool_calls, ai_agent_turns, "
            "ai_agent_sessions, ai_agents, ai_model_profiles, ai_model_secrets, "
            "ai_model_provider_accounts, conversation_activities, "
            "conversation_participants, conversations, customer_identities, "
            "customers CASCADE"
        )
    finally:
        await connection.close()

    class _AgentStack:
        def __init__(self) -> None:
            self.service = service
            self.provider = fake_provider
            self.script = fake_provider.script
            self.vault = vault
            self.database = te.database
            self.settings = te.settings
            self.event_platform = te.event_platform
            self.tool_engine = te.engine
            self.tool_registry = te.registry
            self.hub = te.hub
            self.customers = customers
            self.conversations = conversations

        def push(self, turn: Any) -> None:
            fake_provider.script.append(turn)

    yield _AgentStack()
    await service.shutdown()


@pytest.fixture
async def workflow_stack(agent_stack: Any) -> Any:
    """P14 service over real PostgreSQL, P04 outbox, P08 and P13 boundaries."""
    import asyncpg

    from nexus_ai.workflows.service import WorkflowService

    agents = agent_stack
    service = WorkflowService(
        agents.database,
        agents.event_platform.publisher,
        agents.tool_registry,
        agents.tool_engine,
        agents.service,
        service_name=agents.settings.service_name,
    )
    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE workflow_transition_history, workflow_step_runs, workflow_runs, "
            "workflow_version_steps, workflow_versions, workflow_definitions CASCADE"
        )
    finally:
        await connection.close()

    class _WorkflowStack:
        def __init__(self) -> None:
            self.service = service
            self.database = agents.database
            self.agent_stack = agents
            self.tool_engine = agents.tool_engine
            self.tool_registry = agents.tool_registry

    return _WorkflowStack()


@pytest.fixture
async def scheduler_stack(workflow_stack: Any) -> Any:
    """P15 Scheduler over real PostgreSQL, P04 outbox and the P14 service boundary."""
    import asyncpg

    from nexus_ai.scheduler.service import SchedulerService

    workflows = workflow_stack
    service = SchedulerService(
        workflows.database,
        workflows.agent_stack.event_platform.publisher,
        workflows.service,
        service_name=workflows.agent_stack.settings.service_name,
    )
    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE scheduler_transition_history, scheduler_occurrences, "
            "scheduler_schedules CASCADE"
        )
    finally:
        await connection.close()

    class _SchedulerStack:
        def __init__(self) -> None:
            self.service = service
            self.database = workflows.database
            self.workflows = workflows.service
            self.workflow_stack = workflows

    return _SchedulerStack()


@pytest.fixture
async def campaign_stack(scheduler_stack: Any, messaging_stack: Any) -> Any:
    """P16 Campaigns over real PostgreSQL and certified P15/P14/P09 boundaries."""
    import asyncpg

    from nexus_ai.campaigns.service import CampaignService

    scheduler = scheduler_stack
    service = CampaignService(
        scheduler.database,
        scheduler.workflow_stack.agent_stack.event_platform.publisher,
        scheduler.service,
        scheduler.workflows,
        messaging_stack.service,
        service_name=scheduler.workflow_stack.agent_stack.settings.service_name,
    )
    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE campaign_transition_history, campaign_organization_throttle_windows, "
            "campaign_throttle_windows, "
            "campaign_suppressions, campaign_policy_epochs, campaign_contact_preferences, "
            "campaign_send_permits, campaign_recipient_attempts, campaign_runs, "
            "campaign_recipients, campaign_audience_snapshots, campaign_revisions, "
            "campaigns CASCADE"
        )
    finally:
        await connection.close()

    class _CampaignStack:
        def __init__(self) -> None:
            self.service = service
            self.database = scheduler.database
            self.scheduler = scheduler.service
            self.workflows = scheduler.workflows
            self.workflow_stack = scheduler.workflow_stack
            self.messaging = messaging_stack

    return _CampaignStack()


@pytest.fixture
async def human_stack(agent_stack: Any, messaging_stack: Any) -> Any:
    """P17 Human Operations over real PostgreSQL, P04, P09 and P13 boundaries."""
    import asyncpg

    from nexus_ai.humans.service import HumanOperationsService

    service = HumanOperationsService(
        agent_stack.database,
        agent_stack.event_platform.publisher,
        messaging_stack.service,
        agent_stack.service,
        service_name=agent_stack.settings.service_name,
    )
    connection = await asyncpg.connect(
        MIGRATION_DSN.replace("postgresql+asyncpg://", "postgresql://", 1), timeout=10
    )
    try:
        await connection.execute(
            "TRUNCATE human_transition_history, human_action_authorizations, "
            "human_handoffs, conversation_ownership, human_assignments, human_work_items, "
            "human_agent_presence, human_queues CASCADE"
        )
    finally:
        await connection.close()

    class _HumanStack:
        def __init__(self) -> None:
            self.service = service
            self.database = agent_stack.database
            self.publisher = agent_stack.event_platform.publisher
            self.agents = agent_stack
            self.messaging = messaging_stack

    return _HumanStack()


def _seed_external_contracts(directory, phase, candidate, gate_prefix):
    """Synthetic test-only external receipts; never create real approvals."""
    from scripts.nxs_control.clean_room_producer import RECEIPT as CLEAN_RECEIPT
    from scripts.nxs_control.clean_room_producer import STEPS, _command, build_receipt
    from scripts.nxs_control.closure_authority import WORKFLOWS
    from scripts.nxs_control.github_ci_producer import EVENTS, _identity
    from scripts.nxs_control.github_ci_producer import RECEIPT as CI_RECEIPT
    from scripts.nxs_control.github_ci_producer import build_receipt as ci_receipt

    prefix = "runs/clean-room-synthetic"
    if (directory / prefix).exists():
        prefix = f"{prefix}-{candidate}"
    run = directory / prefix
    run.mkdir()
    for name, value in {
        "head-before.txt": candidate,
        "head-after.txt": candidate,
        "status-before.txt": "",
        "status-after.txt": "",
        "tree.txt": _git(directory.parents[2], "ls-tree", "-r", candidate),
        "stdout.log": "SYNTHETIC_TEST_FIXTURE\nCLEAN_ROOM: PASS\n",
        "stderr.log": "",
        "exit.txt": "0",
        "steps.log": "\n".join(STEPS) + "\n",
    }.items():
        (run / name).write_text(value)
    for name in ("collection.json", "test-family-capture.json", "pytest.xml", "coverage.json"):
        (run / name).write_bytes((directory / gate_prefix / name).read_bytes())
    _write(
        run / "execution.json",
        {
            "phase": phase,
            "implementation_commit": candidate,
            "command": _command("/synthetic/clean-room"),
            "exit_code": 0,
            "scope": "DEDICATED_LAB_EXECUTION_NOT_AUTHORITY",
        },
    )
    _write(
        directory / CLEAN_RECEIPT,
        build_receipt(directory, phase, candidate, prefix, _command("/synthetic/clean-room")),
    )
    repo, branch, number = _identity(directory, phase, candidate)
    raw = {
        "pr": {
            "number": number,
            "state": "open",
            "head": {"sha": candidate, "ref": branch, "repo": {"full_name": repo}},
            "base": {"repo": {"full_name": repo}},
        },
        "workflows": {},
    }
    for i, (event, workflow) in enumerate((e, w) for e in EVENTS for w in WORKFLOWS):
        run_id = i + 1
        raw["workflows"][f"{event}/{workflow}"] = {
            "runs": [
                {
                    "id": run_id,
                    "head_sha": candidate,
                    "event": event,
                    "status": "completed",
                    "conclusion": "success",
                    "run_attempt": 1,
                    "pull_requests": [{"number": number}],
                }
            ],
            "run_id": run_id,
            "attempt": 1,
            "jobs": [
                {
                    "name": name,
                    "status": "completed",
                    "conclusion": "success",
                    "run_id": run_id,
                    "run_attempt": 1,
                    "head_sha": candidate,
                }
                for name in sorted(WORKFLOWS[workflow])
            ],
        }
    ci_prefix = "runs/github-ci-synthetic"
    if (directory / ci_prefix).exists():
        ci_prefix = f"{ci_prefix}-{candidate}"
    name = f"{ci_prefix}/snapshot.json"
    (directory / name).parent.mkdir()
    _write(directory / name, raw)
    _write(directory / CI_RECEIPT, ci_receipt(directory, phase, candidate, name))
