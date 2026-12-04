"""Stage lifecycle JSON writes and coordinate cooperating readers and writers."""

from __future__ import annotations

import inspect
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass, field
from functools import wraps
from pathlib import Path
from typing import Any, ParamSpec, TypeVar

from scripts.nxs_control import transaction as tx
from scripts.nxs_control.core import ControlError, git, repository_root

P = ParamSpec("P")
T = TypeVar("T")


@dataclass
class Scope:
    root: Path
    writable: bool
    head: str
    before: dict[str, bytes | None] = field(default_factory=dict)
    after: dict[str, bytes] = field(default_factory=dict)


_scope: ContextVar[Scope | None] = ContextVar("nxs_transaction_scope", default=None)


def staged_read(path: Path) -> bytes | None:
    scope = _scope.get()
    if scope is None:
        return None
    try:
        name = str(path.absolute().relative_to(scope.root))
    except ValueError:
        return None
    return scope.after.get(name)


def staged_paths(directory: Path) -> list[Path]:
    scope = _scope.get()
    if scope is None:
        return []
    return [
        scope.root / name
        for name in scope.after
        if (scope.root / name).parent == directory.absolute()
    ]


def stage_write(path: Path, value: dict[str, Any]) -> bool:
    scope = _scope.get()
    if scope is None:
        return False
    if not scope.writable:
        raise ControlError("write attempted in read-only transaction")
    try:
        name = str(path.absolute().relative_to(scope.root))
    except ValueError as exc:
        raise ControlError("write outside transaction worktree") from exc
    target = tx._target(scope.root, name)
    if name not in scope.before:
        scope.before[name] = tx._read(target)
    scope.after[name] = tx._encode(value)
    return True


def controlled(*, write: bool) -> Callable[[Callable[P, T]], Callable[P, T]]:
    def decorate(function: Callable[P, T]) -> Callable[P, T]:
        signature = inspect.signature(function)

        @wraps(function)
        def wrapped(*args: P.args, **kwargs: P.kwargs) -> T:
            bound = signature.bind(*args, **kwargs)
            root = Path(bound.arguments.get("root") or repository_root()).resolve()
            scope = _scope.get()
            if scope is not None:
                if scope.root != root or (write and not scope.writable):
                    raise ControlError("incompatible nested repository transaction")
                return function(*args, **kwargs)
            with tx.fence(root, shared=not write) as directory:
                scope = Scope(root, write, git(root, "rev-parse", "HEAD"))
                token = _scope.set(scope)
                try:
                    result = function(*args, **kwargs)
                    if write:
                        tx.publish_locked(
                            root, directory, scope.before, scope.after, expected_head=scope.head
                        )
                    return result
                finally:
                    _scope.reset(token)

        return wrapped

    return decorate
