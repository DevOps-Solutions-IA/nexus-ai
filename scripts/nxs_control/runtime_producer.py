"""Local migration and graceful shutdown receipts, bound to actual image evidence.

This verifies consistency, not independent executor authentication.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from scripts.nxs_control.container_producer import MACHINES
from scripts.nxs_control.container_producer import verify as verify_image
from scripts.nxs_control.core import ControlError, load_json
from scripts.nxs_control.evidence_integrity import _file

GATES = frozenset({"migration_validation", "graceful_shutdown"})
RECEIPT = "runtime-qualification.json"
RAW = (
    "bootstrap.log",
    "upgrade.log",
    "alembic-check.log",
    "schema.log",
    "health-state.json",
    "live.code",
    "live.json",
    "ready.code",
    "ready.json",
    "app.log",
    "app-state.json",
    "runtime-identity.txt",
    "validation.exit",
    "volumes-before.txt",
    "volumes-start.txt",
    "volumes-end.txt",
    "missing-volumes.txt",
    "head.sha",
    "post-status.txt",
)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_runtime(
    directory: Path, phase: str, candidate: str, arch: str, image_receipt: Path
) -> dict[str, str]:
    """Require exact image, successful migrations, healthy service and clean stop."""
    image_hashes = verify_image(image_receipt.parent, phase, candidate, arch)
    doc = load_json(_file(directory, "receipt.json"))
    image = load_json(image_receipt)["image"]
    if (
        doc.get("phase") != phase
        or doc.get("implementation_commit") != candidate
        or doc.get("architecture") != arch
        or doc.get("image") != image
        or doc.get("image_receipt_sha256") != image_hashes["receipt.json"]
        or doc.get("result") != "PASS"
    ):
        raise ControlError("runtime receipt identity mismatch")
    hashes = {name: _digest(_file(directory, name)) for name in RAW}
    if doc.get("sha256") != hashes:
        raise ControlError("runtime artifact digest mismatch")

    def read(name: str) -> str:
        return _file(directory, name).read_text()

    try:
        state = json.loads(read("app-state.json"))
        health = json.loads(read("health-state.json"))
        schema = json.loads(read("schema.log"))
        ready = json.loads(read("ready.json"))
        live = json.loads(read("live.json"))
        if (
            read("head.sha").strip() != candidate
            or read("post-status.txt").strip()
            or read("validation.exit").strip() != "0"
            or read("runtime-identity.txt").strip() != f"{image} 65532:65532"
        ):
            raise ControlError("runtime candidate or image mismatch")
        if (
            "NXS DB BOOTSTRAP: OK" not in read("bootstrap.log").splitlines()
            or "No new upgrade operations detected." not in read("alembic-check.log")
            or schema["violations"] != []
            or not read("upgrade.log").strip()
        ):
            raise ControlError("migration or schema verification failed")
        if (
            health["Status"] != "healthy"
            or health["FailingStreak"] != 0
            or not health["Log"]
            or health["Log"][-1]["ExitCode"] != 0
            or read("live.code").strip() != "200"
            or read("ready.code").strip() != "200"
            or live["status"] != "alive"
            or ready["status"] != "READY"
        ):
            raise ControlError("runtime health verification failed")
        deps = ready["dependencies"]
        required = {"postgresql", "valkey", "nats", "event_platform"}
        up = {d["name"] for d in deps if d["required"] is True and d["status"] == "UP"}
        if not required <= up:
            raise ControlError("required runtime dependencies not healthy")
        if (
            state["Status"] != "exited"
            or state["Running"] is not False
            or state["OOMKilled"] is not False
            or type(state["ExitCode"]) is not int
            or state["ExitCode"] != 0
            or read("app.log").count("Application shutdown complete") != 2
        ):
            raise ControlError("graceful shutdown verification failed")
        before, start, end = (
            set(read(name).splitlines())
            for name in ("volumes-before.txt", "volumes-start.txt", "volumes-end.txt")
        )
        if not before <= start <= end or read("missing-volumes.txt").strip():
            raise ControlError("runtime volume custody failed")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ControlError("invalid raw runtime evidence") from exc
    if hashes != {name: _digest(_file(directory, name)) for name in RAW}:
        raise ControlError("runtime evidence changed during verification")
    from scripts.nxs_control.runtime_commands import verify_commands

    command_digests = verify_commands(directory, phase, candidate, image, arch)
    if any(name in hashes and hashes[name] != digest for name, digest in command_digests.items()):
        raise ControlError("runtime command evidence differs from raw receipt")
    return {"receipt.json": _digest(_file(directory, "receipt.json")), **hashes, **command_digests}


def verify_multiarch_runtime(directory: Path, phase: str, candidate: str) -> dict[str, str]:
    from scripts.nxs_control.container_producer import MULTIARCH_RECEIPT, verify_multiarch

    digests = verify_multiarch(directory, phase, candidate)
    path = _file(directory, RECEIPT)
    doc = load_json(path)
    image_refs = load_json(_file(directory, MULTIARCH_RECEIPT))["architectures"]
    refs = doc.get("architectures")
    if (
        doc.get("phase") != phase
        or doc.get("implementation_commit") != candidate
        or doc.get("result") != "PASS"
        or not isinstance(refs, dict)
        or set(refs) != set(MACHINES)
    ):
        raise ControlError("both exact runtime architectures required")
    digests[RECEIPT] = _digest(path)
    for arch, ref in refs.items():
        if not isinstance(ref, str) or not re.fullmatch(
            rf"runs/runtime-{arch}-[a-z0-9][a-z0-9-]{{0,39}}/receipt\.json", ref
        ):
            raise ControlError("invalid runtime receipt path")
        receipt = _file(directory, ref)
        prefix = str(Path(ref).parent)
        result = verify_runtime(
            receipt.parent, phase, candidate, arch, _file(directory, image_refs[arch])
        )
        for name, digest in result.items():
            full = f"{prefix}/{name}"
            if _digest(_file(directory, full)) != digest:
                raise ControlError("runtime receipt changed")
            digests[full] = digest
    return digests
