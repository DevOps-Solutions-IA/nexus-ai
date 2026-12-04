"""Repository-scoped cooperating Linux worker leases; not cross-host authority."""

from __future__ import annotations

import fcntl
import os
import stat
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from scripts.nxs_control.core import ControlError, git


class CustodyBlocked(ControlError):
    pass


@contextmanager
def lease(directory: Path, *, exclusive: bool) -> Iterator[int]:
    if directory.is_symlink() or directory.resolve() != directory.absolute():
        raise CustodyBlocked("unsafe custody directory")
    info = directory.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise CustodyBlocked("custody directory must be private and owned")
    path = directory / "workers.fence"
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        opened = os.fstat(fd)
        if (
            not stat.S_ISREG(opened.st_mode)
            or opened.st_uid != os.getuid()
            or opened.st_nlink != 1
            or opened.st_mode & 0o077
        ):
            raise CustodyBlocked("invalid worker fence identity")
        try:
            fcntl.flock(fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise CustodyBlocked("worker or exclusive custody active") from exc
        if path.stat().st_ino != opened.st_ino or path.stat().st_dev != opened.st_dev:
            raise CustodyBlocked("worker fence changed")
        yield fd
    finally:
        # Close only: unlocking here would release the shared open-file
        # description even while an explicitly inherited worker FD survives.
        os.close(fd)


@contextmanager
def repository_worker_lease(root: Path, *, exclusive: bool = False) -> Iterator[int]:
    """Use one private fence shared by all worktrees of the same Git repository."""
    common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    directory = common / "nxs-worker-custody"
    try:
        directory.mkdir(mode=0o700, exist_ok=True)
        with lease(directory, exclusive=exclusive) as fd:
            yield fd
    except OSError as exc:
        raise CustodyBlocked("worker custody unavailable") from exc


def run_worker_command(
    root: Path, command: tuple[str, ...], *, timeout: float
) -> subprocess.CompletedProcess[str]:
    """Launch a cooperating child with its own inherited repository lease.

    Callers must explicitly use this API at each subprocess boundary. Ordinary
    subprocess calls, Docker daemon workers and remote hosts are not covered.
    The lease remains inherited if the immediate supervisor terminates.
    """
    with repository_worker_lease(root) as fd:
        return subprocess.run(  # noqa: S603 - caller supplies an explicit argument vector, no shell
            command,
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
            pass_fds=(fd,),
        )
