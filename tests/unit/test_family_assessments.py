from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.nxs_control.core import ControlError
from scripts.nxs_control.family_assessments import FAMILIES, reconcile_families


def run_fixture(root: Path, *, failure: bool = False, selection: bool = False) -> tuple[Path, Path]:
    for prefix in FAMILIES.values():
        folder = root / prefix
        folder.mkdir(parents=True)
        body = "assert False" if failure and prefix == "tests/security/" else "assert True"
        (folder / ("test_" + folder.name + ".py")).write_text(
            "import pytest\n@pytest.mark.parametrize('value',[1,2],ids=['a::b','c'])\n"
            f"def test_case(value):\n    {body}\n"
        )
    capture, xml = root / "capture.json", root / "results.xml"
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-c",
        "/dev/null",
        "--rootdir",
        str(root),
        "-p",
        "no:cacheprovider",
        "-p",
        "scripts.nxs_control.pytest_family_capture",
        f"--nxs-family-report={capture}",
        f"--junitxml={xml}",
        "-q",
        str(root / "tests"),
    ]
    if selection:
        command.extend(["-k", "unit"])
    env = {
        **os.environ,
        "PYTHONPATH": str(Path(__file__).resolve().parents[2]),
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    result = subprocess.run(  # noqa: S603 - fixed test interpreter and isolated synthetic fixture
        command,
        cwd=Path(__file__).resolve().parents[2],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == (1 if failure else 0), result.stdout + result.stderr
    return capture, xml


def test_real_pytest_family_capture(tmp_path):
    capture, xml = run_fixture(tmp_path)
    result = reconcile_families(capture, xml)
    assert result["collected"] == result["passed"] == 12
    assert all(f["result"] == "PASS" and f["passed"] == 2 for f in result["families"].values())
    assert result["certification_claim"] is False


def test_failed_family_cannot_promote_other_families(tmp_path):
    capture, xml = run_fixture(tmp_path, failure=True)
    result = reconcile_families(capture, xml)
    assert result["result"] == "FAIL"
    assert result["passed"] == 10
    assert not any(f["result"] == "PASS" for f in result["families"].values())


def test_deselected_run_rejected(tmp_path):
    capture, xml = run_fixture(tmp_path, selection=True)
    with pytest.raises(ControlError, match="collection incomplete"):
        reconcile_families(capture, xml)


def test_omitted_and_duplicated_stage_rejected(tmp_path):
    capture, xml = run_fixture(tmp_path)
    data = json.loads(capture.read_text())
    original = capture.read_bytes()
    data["reports"].append(data["reports"][0])
    capture.write_text(json.dumps(data))
    with pytest.raises(ControlError, match="duplicate"):
        reconcile_families(capture, xml)
    data = json.loads(original)
    data["reports"].pop()
    capture.write_text(json.dumps(data))
    with pytest.raises(ControlError, match="outcomes differ"):
        reconcile_families(capture, xml)
