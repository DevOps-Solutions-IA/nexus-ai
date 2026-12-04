"""Recoverable, cooperative repository-wide publication for lifecycle documents.

Journal and receipts live in the common Git directory, never in tracked state.
Recovery is explicit and refuses a different worktree, HEAD or divergent bytes.
"""

from __future__ import annotations

import base64
import fcntl
import hashlib
import json
import os
import re
import tempfile
import uuid
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, git


def _digest(value: bytes | None) -> str | None:
    return hashlib.sha256(value).hexdigest() if value is not None else None


def _read(path: Path) -> bytes | None:
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ControlError("transaction path is a symlink")
    return path.read_bytes() if path.exists() else None


def _sync(directory: Path) -> None:
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _replace(path: Path, data: bytes) -> None:
    fd, name = tempfile.mkstemp(prefix=".nxs-stage-", dir=path.parent)
    staged = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staged, path)
        _sync(path.parent)
    finally:
        staged.unlink(missing_ok=True)


def _encode(document: dict[str, Any]) -> bytes:
    return (json.dumps(document, sort_keys=True, indent=2) + "\n").encode()


def _target(root: Path, name: str) -> Path:
    if (
        name
        not in {
            ".nxs/project-state.json",
            ".nxs/phase-registry.json",
            ".nxs/requirements.json",
            ".nxs/readiness.json",
            ".nxs/execution-lock.json",
        }
        and not re.fullmatch(r"\.nxs/phases/NXS-P[0-9]{2}\.json", name)
        and not re.fullmatch(r"\.nxs/(?:suspension|resumption)-[0-9a-f]{32}\.json", name)
        and not re.fullmatch(
            r"\.nxs/evidence/NXS-P[0-9]{2}/(?:quality-gates|tests|quality-matrix|closure-evidence-digests)\.json",
            name,
        )
    ):
        raise ControlError("transaction target outside lifecycle allowlist")
    path = root / name
    _read(path)
    return path


def journal_directory(root: Path) -> Path:
    common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    directory = common / "nxs-transactions"
    if directory.is_symlink():
        raise ControlError("transaction journal is a symlink")
    directory.mkdir(mode=0o700, exist_ok=True)
    _sync(common)
    return directory


@contextmanager
def fence(root: Path, *, recovery: bool = False, shared: bool = False) -> Iterator[Path]:
    directory = journal_directory(root)
    flags = os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW
    fd = os.open(directory / "fence", flags, 0o600)
    try:
        try:
            fcntl.flock(fd, (fcntl.LOCK_SH if shared else fcntl.LOCK_EX) | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ControlError("repository transaction busy") from exc
        if not recovery and (directory / "intent.json").exists():
            raise ControlError("repository transaction requires recovery")
        yield directory
    finally:
        os.close(fd)


def _apply(root: Path, directory: Path, record: dict[str, Any]) -> None:
    if record.get("root") != str(root.resolve()) or record.get("head") != git(
        root, "rev-parse", "HEAD"
    ):
        raise ControlError("transaction worktree or HEAD changed")
    key = record.get("id")
    if not isinstance(key, str) or not re.fullmatch(r"[a-f0-9]{32}", key):
        raise ControlError("invalid transaction identity")
    entries = record.get("entries")
    if not isinstance(entries, dict) or not entries:
        raise ControlError("empty transaction")
    paths: list[tuple[Path, bytes]] = []
    for name, entry in entries.items():
        path = _target(root, name)
        try:
            data = base64.b64decode(entry["after"], validate=True)
            if _digest(data) != entry["after_sha256"]:
                raise ControlError("transaction journal digest mismatch")
            old = entry["before_sha256"]
            prior = entry["before"]
            prior_bytes = None if prior is None else base64.b64decode(prior, validate=True)
            if _digest(prior_bytes) != old:
                raise ControlError("transaction original digest mismatch")
            if old is not None and not re.fullmatch(r"[a-f0-9]{64}", old):
                raise ControlError("invalid original digest")
        except (KeyError, TypeError, ValueError) as exc:
            raise ControlError("invalid transaction entry") from exc
        if _digest(_read(path)) not in (old, _digest(data)):
            raise ControlError("transaction external divergence")
        paths.append((path, data))
    receipt = directory / f"receipt-{key}.json"
    if receipt.exists():
        raise ControlError("transaction receipt already exists")
    for path, data in paths:
        if _read(path) != data:
            _replace(path, data)
    os.replace(directory / "intent.json", receipt)
    _sync(directory)


def publish_locked(
    root: Path,
    directory: Path,
    before: dict[str, bytes | None],
    after: dict[str, bytes],
    *,
    expected_head: str | None = None,
) -> None:
    if expected_head is not None and git(root, "rev-parse", "HEAD") != expected_head:
        raise ControlError("transaction HEAD changed before publication")
    if not after:
        return
    if before.keys() != after.keys() or (directory / "intent.json").exists():
        raise ControlError("transaction publication conflict")
    entries = {}
    for name, data in after.items():
        path = _target(root, name)
        if _read(path) != before[name]:
            raise ControlError("transaction stale snapshot")
        prior = before[name]
        entries[name] = {
            "before_sha256": _digest(before[name]),
            "before": None if prior is None else base64.b64encode(prior).decode("ascii"),
            "after_sha256": _digest(data),
            "after": base64.b64encode(data).decode("ascii"),
        }
    record = {
        "id": uuid.uuid4().hex,
        "root": str(root.resolve()),
        "head": git(root, "rev-parse", "HEAD"),
        "entries": entries,
    }
    _replace(directory / "intent.json", _encode(record))
    _apply(root, directory, record)


def _requires_suspension_recovery(record: dict[str, Any]) -> bool:
    entries = record.get("entries")
    if not isinstance(entries, dict) or not entries:
        raise ControlError("invalid journal entries")
    if any(
        re.fullmatch(r"\.nxs/(?:suspension|resumption)-[0-9a-f]{32}\.json", name)
        for name in entries
    ):
        return True
    # Detect a reservation change even if the archive is absent or malformed.
    state = entries.get(".nxs/project-state.json")
    if state is None:
        return False
    try:

        def reservation(encoded: str | None) -> Any:
            if encoded is None:
                return None
            return json.loads(base64.b64decode(encoded, validate=True)).get(
                "suspension_reservation"
            )

        return bool(reservation(state["before"]) != reservation(state["after"]))
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise ControlError("invalid journal state projection") from exc


RecoveryAuthority = Callable[[Path, str, str], AbstractContextManager[None]]


def recover(
    root: Path,
    *,
    expected_id: str | None = None,
    suspension_authority: RecoveryAuthority | None = None,
) -> bool:
    with fence(root, recovery=True) as directory:
        raw = _read(directory / "intent.json")
        if raw is None:
            return False
        try:
            record = json.loads(raw)
            if not isinstance(record, dict):
                raise ControlError("invalid journal")
        except (ValueError, TypeError) as exc:
            raise ControlError("invalid journal") from exc
        if expected_id is not None and record.get("id") != expected_id:
            raise ControlError("transaction identity does not match recovery authorization")
        if _requires_suspension_recovery(record):
            if suspension_authority is None or expected_id is None:
                raise ControlError("qualified suspension recovery authorization required")
            # Authority must bind the durable intent and hold process custody
            # through replay. The generic CLI never supplies this callback.
            with suspension_authority(root, expected_id, hashlib.sha256(raw).hexdigest()):
                if _read(directory / "intent.json") != raw:
                    raise ControlError("suspension recovery journal changed")
                _apply(root, directory, record)
        else:
            _apply(root, directory, record)
        return True
