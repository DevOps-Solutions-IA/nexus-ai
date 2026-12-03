"""Negative tests for external receipts. All synthetic, not a certification."""

import pytest

from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.evidence_integrity import seal
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition


@pytest.fixture
def external(lifecycle_repo, seed_evidence, commit_all):
    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    return lifecycle_repo / ".nxs/evidence/NXS-P01", candidate


@pytest.mark.parametrize("gate", ["clean_room", "github_ci"])
def test_reseal_rejects_unrelated_external_source(external, gate):
    directory, candidate = external
    path = directory / "gate-assessments.json"
    doc = load_json(path)
    doc["assessments"][gate]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, doc)
    with pytest.raises(ControlError):
        seal(directory, "NXS-P01", candidate)


@pytest.mark.parametrize(
    "mutation", ["head", "failed", "missing_step", "collection", "receipt", "coverage", "command"]
)
def test_rejects_invalid_clean_room(external, mutation):
    from scripts.nxs_control.clean_room_producer import RECEIPT, verify

    directory, candidate = external
    run = directory / "runs/clean-room-synthetic"
    if mutation == "head":
        (run / "head-after.txt").write_text("b" * 40)
    elif mutation == "failed":
        (run / "exit.txt").write_text("1")
    elif mutation == "missing_step":
        (run / "steps.log").write_text("regression\n")
    elif mutation == "collection":
        path = run / "collection.json"
        doc = load_json(path)
        doc["collected"].pop()
        write_json(path, doc)
    elif mutation == "receipt":
        path = directory / RECEIPT
        doc = load_json(path)
        doc["certification_claim"] = True
        write_json(path, doc)
    elif mutation == "command":
        path = run / "execution.json"
        doc = load_json(path)
        doc["command"] = ["echo", "CLEAN_ROOM: PASS"]
        write_json(path, doc)
    else:
        path = run / "coverage.json"
        doc = load_json(path)
        doc["totals"]["percent_covered"] = 89
        write_json(path, doc)
    with pytest.raises(ControlError):
        verify(directory, "NXS-P01", candidate, "runs/gate-synthetic")


@pytest.mark.parametrize(
    "mutation",
    [
        "sha",
        "missing_event",
        "newer_failure",
        "job_failure",
        "attempt",
        "foreign_repo",
        "duplicate_run",
    ],
)
def test_rejects_invalid_github_snapshot(external, mutation):
    from scripts.nxs_control.github_ci_producer import _identity, validate_snapshot

    directory, candidate = external
    repo, branch, number = _identity(directory, "NXS-P01", candidate)
    raw = load_json(directory / "runs/github-ci-synthetic/snapshot.json")
    entry = raw["workflows"]["push/ci.yml"]
    if mutation == "sha":
        raw["pr"]["head"]["sha"] = "b" * 40
    elif mutation == "missing_event":
        raw["workflows"].pop("pull_request/ci.yml")
    elif mutation == "newer_failure":
        entry["runs"].append({**entry["runs"][0], "id": 50, "conclusion": "failure"})
    elif mutation == "job_failure":
        entry["jobs"][0]["conclusion"] = "failure"
    elif mutation == "attempt":
        entry["jobs"][0]["run_attempt"] = 2
    elif mutation == "foreign_repo":
        raw["pr"]["head"]["repo"]["full_name"] = "other/repo"
    else:
        entry["runs"].append(dict(entry["runs"][0]))
    with pytest.raises(ControlError):
        validate_snapshot(raw, repo, branch, candidate, number)


def test_external_receipts_do_not_grant_authority(external):
    from scripts.nxs_control.clean_room_producer import RECEIPT as CLEAN
    from scripts.nxs_control.github_ci_producer import RECEIPT as CI

    directory, candidate = external
    assert not load_json(directory / CLEAN)["certification_claim"]
    assert not load_json(directory / CI)["certification_claim"]
    assert load_json(directory / CI)["job_count"] == 14
    assert seal(directory, "NXS-P01", candidate)["sha256"]
