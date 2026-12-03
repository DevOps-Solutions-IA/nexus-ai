"""Synthetic runtime evidence cases, kept distinct from real lab execution."""

import hashlib
import shutil

import pytest

from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.runtime_producer import verify_multiarch_runtime
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition


@pytest.fixture
def runtime_evidence(lifecycle_repo, seed_evidence, commit_all, tmp_path):
    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = tmp_path / "runtime-evidence-copy"
    shutil.copytree(lifecycle_repo / ".nxs/evidence/NXS-P01", directory)
    return directory, candidate


def test_both_runtime_architectures(runtime_evidence):
    directory, candidate = runtime_evidence
    assert len(verify_multiarch_runtime(directory, "NXS-P01", candidate)) == 60


@pytest.mark.parametrize(
    "name,value",
    [
        ("validation.exit", "1"),
        ("runtime-identity.txt", "wrong"),
        ("schema.log", '{"violations":["missing policy"]}'),
        ("alembic-check.log", "new changes"),
        ("live.code", "503"),
        ("ready.code", "503"),
        ("app-state.json", '{"Status":"exited","Running":false,"OOMKilled":true,"ExitCode":0}'),
        ("app.log", "Application shutdown complete"),
        ("volumes-end.txt", "new\n"),
        ("head.sha", "b" * 40),
        ("post-status.txt", " M src/file.py"),
    ],
)
def test_resealed_bad_runtime_rejected(runtime_evidence, name, value):
    directory, candidate = runtime_evidence
    runtime = directory / "runs/runtime-amd64-synthetic"
    (runtime / name).write_text(value)
    receipt = load_json(runtime / "receipt.json")
    receipt["sha256"][name] = hashlib.sha256((runtime / name).read_bytes()).hexdigest()
    write_json(runtime / "receipt.json", receipt)
    with pytest.raises(ControlError):
        verify_multiarch_runtime(directory, "NXS-P01", candidate)
