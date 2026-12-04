"""Actual supervisor exit and inherited worker lease on a private filesystem."""

import subprocess
import sys
import time

import pytest

from scripts.nxs_control.worker_custody import CustodyBlocked, lease


def test_actual_supervisor_exit_retains_worker_lease(tmp_path):
    scope = tmp_path / "scope"
    scope.mkdir(mode=0o700)
    ready, release = scope / "ready", scope / "release"
    worker = """import pathlib,sys,time
ready,release=map(pathlib.Path,sys.argv[1:])
ready.write_text('ready')
deadline=time.monotonic()+10
while not release.exists() and time.monotonic()<deadline:
    time.sleep(.02)
"""
    supervisor = """import subprocess,sys,pathlib,os
from scripts.nxs_control.worker_custody import lease
scope=pathlib.Path(sys.argv[1])
with lease(scope,exclusive=False) as fd:
    subprocess.Popen([sys.executable,'-c',sys.argv[2],str(scope/'ready'),str(scope/'release')],
                     pass_fds=(fd,),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    os._exit(0)
"""
    try:
        result = subprocess.run(  # noqa: S603 - fixed test interpreter and literal fixture program
            [sys.executable, "-c", supervisor, str(scope), worker], timeout=5
        )
        assert result.returncode == 0
        deadline = time.monotonic() + 5
        while not ready.exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        assert ready.exists()
        with pytest.raises(CustodyBlocked, match="active"), lease(scope, exclusive=True):
            pass
    finally:
        release.write_text("release")
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            with lease(scope, exclusive=True):
                return
        except CustodyBlocked:
            time.sleep(0.02)
    pytest.fail("inherited worker lease was not released")
