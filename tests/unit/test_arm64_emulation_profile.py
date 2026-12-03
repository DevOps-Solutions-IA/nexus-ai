"""Fail-closed preparation of the dedicated AMD64 clean-room host."""

import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/prepare-arm64-emulation.sh"
PIN = "tonistiigi/binfmt@sha256:400a4873b838d1b89194d982c45e5fb3cda4593fbfd7e08a02e76b03b21166f0"


def test_clean_room_and_ci_use_pinned_emulation_before_tests():
    clean = (ROOT / "scripts/clean-room.sh").read_text()
    profile = SCRIPT.read_text()
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    assert (
        clean.index("bash scripts/prepare-arm64-emulation.sh")
        < clean.index("bash scripts/build-sip-fixtures.sh")
        < clean.index("uv run pytest")
    )
    assert "tonistiigi/binfmt" not in clean
    assert profile.count(PIN) == 1
    assert ci.count(f"image: {PIN}") == 2
    assert "qemu/v10.2.3" in profile


@pytest.mark.parametrize(
    "mode, expected",
    [
        ("no_consent", "requires NXS_CLEAN_ROOM_DEDICATED_LAB"),
        ("remote", "requires a local Linux AMD64"),
        ("busy", "Stop active lab test/build jobs"),
        ("wrong_version", "qemu/v0.0.0"),
    ],
)
def test_refuses_invalid_environment_before_privileged_registration(tmp_path, mode, expected):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    calls = tmp_path / "docker.calls"
    mock_docker = bin_dir / "docker"
    mock_docker.write_text(
        """#!/bin/bash
echo "$*" >> "$MOCK_CALLS"
case "$1" in
context) echo unix:///var/run/docker.sock ;;
info) echo linux/x86_64 ;;
pull) exit 0 ;;
run) echo 'binfmt/mock qemu/v0.0.0' ;;
*) exit 99 ;;
esac
"""
    )
    mock_docker.chmod(0o755)
    for name, result in [
        ("uname", "echo x86_64"),
        ("pgrep", "exit 0" if mode == "busy" else "exit 1"),
    ]:
        f = bin_dir / name
        f.write_text(f"#!/bin/bash\n{result}\n")
        f.chmod(0o755)
    env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", MOCK_CALLS=str(calls))
    env.pop("DOCKER_HOST", None)
    env.pop("NXS_CLEAN_ROOM_DEDICATED_LAB", None)
    if mode != "no_consent":
        env["NXS_CLEAN_ROOM_DEDICATED_LAB"] = "1"
    if mode == "remote":
        env["DOCKER_HOST"] = "tcp://example.invalid:2376"
    # Fixed repository script, with a test-controlled PATH and no shell interpolation.
    result = subprocess.run(  # noqa: S603
        ["/bin/bash", str(SCRIPT)], env=env, capture_output=True, text=True, timeout=10, check=False
    )
    assert result.returncode != 0
    assert expected in result.stdout + result.stderr
    log = calls.read_text() if calls.exists() else ""
    assert "--privileged" not in log
    if mode in {"no_consent", "remote"}:
        assert not log
