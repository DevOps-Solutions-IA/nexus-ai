"""Synthetic closure custody tests, including rejection before writes."""

import pytest

from scripts.nxs_control.closure_evidence import require_candidate_tree
from scripts.nxs_control.core import ControlError, load_json, write_json
from scripts.nxs_control.evidence_integrity import require_evidence_integrity
from scripts.nxs_start.__main__ import start
from scripts.nxs_state.__main__ import transition


def test_stage_b_manifest_cannot_weaken_gates(lifecycle_repo, commit_all):
    start("NXS-P01", "codex", root=lifecycle_repo)
    candidate = commit_all("implementation")
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    require_candidate_tree(lifecycle_repo, "NXS-P01", candidate)
    path = lifecycle_repo / ".nxs/phases/NXS-P01.json"
    manifest = load_json(path)
    manifest["mandatory_gates"].pop()
    write_json(path, manifest)
    with pytest.raises(ControlError, match="Stage B"):
        require_candidate_tree(lifecycle_repo, "NXS-P01", candidate)


@pytest.mark.parametrize(
    "mutation", ["tamper", "missing", "traversal", "fragment", "symlink", "stale"]
)
def test_digest_receipt_rejects_changed_evidence(
    lifecycle_repo, seed_evidence, commit_all, mutation
):
    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    require_evidence_integrity(directory, "NXS-P01", candidate)
    path = directory / "quality-gates.json"
    if mutation == "tamper":
        path.write_text(path.read_text() + " ")
    elif mutation == "missing":
        path.unlink()
    elif mutation == "symlink":
        saved = directory / "saved.json"
        path.rename(saved)
        path.symlink_to(saved)
    elif mutation == "stale":
        candidate = "b" * 40
    else:
        matrix_path = directory / "quality-matrix.json"
        matrix = load_json(matrix_path)
        key = next(iter(matrix["gates"]))
        matrix["evidence_sources"][key] = [
            "../outside.json" if mutation == "traversal" else "quality-gates.json#unknown"
        ]
        write_json(matrix_path, matrix)
    with pytest.raises(ControlError):
        require_evidence_integrity(directory, "NXS-P01", candidate)


def test_raw_counts_must_agree_even_if_receipt_is_resealed(
    lifecycle_repo, seed_evidence, commit_all
):
    from scripts.nxs_control.evidence_integrity import seal

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "tests.json"
    doc = load_json(path)
    doc["passed"] += 1
    write_json(path, doc)
    with pytest.raises(ControlError, match="disagrees with raw"):
        seal(directory, "NXS-P01", candidate)


def test_matrix_producer_preserves_previous_records(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    before = (directory / "quality-matrix.json").read_bytes()
    result = record_matrix(lifecycle_repo, "NXS-P01")
    assert result["mandatory_gate_count"] == 45
    assert any(
        path.read_bytes() == before
        for path in (directory / "runs").glob("matrix-*/previous-quality-matrix.json")
    )
    require_evidence_integrity(directory, "NXS-P01", candidate)


def test_matrix_producer_rejects_missing_assessment_without_writes(
    lifecycle_repo, seed_evidence, commit_all
):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    data = load_json(path)
    data["assessments"].pop(next(iter(data["assessments"])))
    write_json(path, data)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="exactly cover"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert all(p.read_bytes() == value for p, value in before.items())


def test_matrix_rejects_tampered_producer_log_without_writes(
    lifecycle_repo, seed_evidence, commit_all
):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    (directory / "runs/gate-synthetic/lint.stdout.log").write_text("tampered")
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="producer log digest mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("gate", ["lint", "coverage", "unit_tests"])
def test_reseal_rejects_unrelated_local_gate_reference(
    lifecycle_repo, seed_evidence, commit_all, gate
):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"][gate]["evidence_sources"] = ["quality-gates.json#details.formatting"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="local gate source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_rejects_unrelated_operational_reference(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"]["documentation"]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="operational gate source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_rejects_unrelated_secret_reference(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"]["secret_scan"]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="secret scan source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_rejects_unrelated_regression_reference(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"]["regression"]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="regression gate source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("gate", ["docker_build", "non_root_runtime", "container_scan"])
def test_reseal_rejects_unrelated_container_reference(
    lifecycle_repo, seed_evidence, commit_all, checkout, gate
):
    from scripts.nxs_close.__main__ import close
    from scripts.nxs_matrix.__main__ import record_matrix

    # P03 is the first real manifest with all three image controls.
    for phase, branch in (
        ("NXS-P01", "feat/nxs-p01-backend-core"),
        ("NXS-P02", "feat/nxs-p02-tenancy"),
    ):
        checkout(branch)
        start(phase, "codex", root=lifecycle_repo)
        transition(phase, "VALIDATING", root=lifecycle_repo)
        candidate = commit_all(f"implementation {phase}")
        seed_evidence(phase)
        close(phase, candidate, root=lifecycle_repo)
    phase = "NXS-P03"
    checkout("feat/nxs-p03-security-auth")
    start(phase, "codex", root=lifecycle_repo)
    transition(phase, "VALIDATING", root=lifecycle_repo)
    commit_all("implementation P03")
    seed_evidence(phase)
    directory = lifecycle_repo / ".nxs/evidence" / phase
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"][gate]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="container gate source mismatch"):
        record_matrix(lifecycle_repo, phase)
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_requires_both_architectures(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "container-qualification.json"
    receipt = load_json(path)
    receipt["architectures"].pop("arm64")
    write_json(path, receipt)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="both container architectures required"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_rejects_unrelated_shutdown_reference(lifecycle_repo, seed_evidence, commit_all):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"]["graceful_shutdown"]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="runtime gate source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


def test_reseal_rejects_unrelated_migration_reference(
    lifecycle_repo, seed_evidence, commit_all, checkout
):
    from scripts.nxs_close.__main__ import close
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    candidate = commit_all("implementation P01")
    seed_evidence("NXS-P01")
    close("NXS-P01", candidate, root=lifecycle_repo)
    checkout("feat/nxs-p02-tenancy")
    start("NXS-P02", "codex", root=lifecycle_repo)
    transition("NXS-P02", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation P02")
    seed_evidence("NXS-P02")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P02"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"]["migration_validation"]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="runtime gate source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P02")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize(
    "gate",
    [
        "execution_guard",
        "generic_phase_start",
        "generic_phase_closure",
        "generic_next_phase_selection",
        "execution_lock_lifecycle",
        "phase_neutral_ci",
    ],
)
def test_reseal_rejects_unrelated_governance_reference(
    lifecycle_repo, seed_evidence, commit_all, gate
):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "gate-assessments.json"
    assessment = load_json(path)
    assessment["assessments"][gate]["evidence_sources"] = ["quality-gates.json"]
    write_json(path, assessment)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError, match="governance prerequisite source mismatch"):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("mutation", ["candidate", "authority", "digest", "missing"])
def test_governance_receipt_cannot_be_forged_or_omitted(
    lifecycle_repo, seed_evidence, commit_all, mutation
):
    from scripts.nxs_matrix.__main__ import record_matrix

    start("NXS-P01", "codex", root=lifecycle_repo)
    transition("NXS-P01", "VALIDATING", root=lifecycle_repo)
    commit_all("implementation")
    seed_evidence("NXS-P01")
    directory = lifecycle_repo / ".nxs/evidence/NXS-P01"
    path = directory / "runs/gate-synthetic/governance-prerequisites.json"
    receipt = load_json(path)
    if mutation == "missing":
        path.unlink()
    else:
        if mutation == "candidate":
            receipt["implementation_commit"] = "f" * 40
        elif mutation == "authority":
            receipt["gates"]["execution_guard"]["operational_authority"] = "PASS"
        else:
            receipt["sha256"][next(iter(receipt["sha256"]))] = "0" * 64
        write_json(path, receipt)
    before = {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()}
    with pytest.raises(ControlError):
        record_matrix(lifecycle_repo, "NXS-P01")
    assert {p: p.read_bytes() for p in directory.rglob("*") if p.is_file()} == before
