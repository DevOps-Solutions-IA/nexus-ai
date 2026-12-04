"""Product classification must track canonical requirements without claiming readiness."""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_saas_product_catalog_covers_canonical_phases_and_requirements():
    catalog = json.loads((ROOT / "docs/product/capability-catalog.json").read_text())
    phases = json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    requirements = json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    groups = catalog["capability_groups"]
    assert len({group["id"] for group in groups}) == len(groups)
    assert Counter(p for group in groups for p in group["phases"]) == Counter(
        phase["id"] for phase in phases
    )
    assert Counter(r for group in groups for r in group["requirements"]) == Counter(
        requirement["id"] for requirement in requirements
    )
    for group in groups:
        assert set(group["requirements"]) == {
            requirement["id"]
            for requirement in requirements
            if requirement["target_phase"] in group["phases"]
        }
        assert group["commercial_boundary"]
        assert all((ROOT / reference).exists() for reference in group["references"])
        assert "status" not in group
        assert "decision" not in group
    assert set(catalog["status_authority"]) == {
        ".nxs/phase-registry.json",
        ".nxs/requirements.json",
        ".nxs/project-state.json",
    }
    assert catalog["commercial_availability_requires"]


def test_saas_product_dossier_is_discoverable():
    for file in (
        "README.md",
        "AGENTS.md",
        "infrastructure/README.md",
        "docs/architecture/components.md",
    ):
        assert "product/" in (ROOT / file).read_text()
    for file in (
        "README.md",
        "commercial-model.md",
        "saas-operating-model.md",
        "frontend-experience.md",
        "capability-catalog.json",
    ):
        assert (ROOT / "docs/product" / file).is_file()


def test_international_market_candidates_do_not_grant_activation():
    data = json.loads((ROOT / "docs/product/market-candidates.json").read_text())
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    assert {m["country"] for m in data["markets"]} == {"CO", "MX", "CL", "PE", "ES", "US", "AE"}
    assert len(data["markets"]) == 7
    for market in data["markets"]:
        assert market["status"] == "DISABLED_PENDING_REVIEW"
        assert market["approved_policy_revision"] is None
        assert market["approved_release"] is None
        assert not market["approval_evidence"]
    owners = [23, 23, 24, 25, 26, 27, 27, 28, 29, 30, 31, 32]
    assert set(data["requirements"]) == {f"NXS-MKT-{i:03d}" for i in range(1, 13)}
    for number, owner in enumerate(owners, 1):
        req = requirements[f"NXS-MKT-{number:03d}"]
        assert req["mandatory"]
        assert req["target_phase"] == f"NXS-P{owner:02d}"
    assert "NXS-MKT-010" in requirements["NXS-CERT-002"]["dependencies"]


def test_payment_planning_is_mandatory_and_bound_to_certification():
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    owners = [23, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32]
    for number, owner in enumerate(owners, 1):
        req = requirements[f"NXS-PAY-{number:03d}"]
        assert req["mandatory"]
        assert req["target_phase"] == f"NXS-P{owner:02d}"
    assert "NXS-PAY-009" in requirements["NXS-CERT-002"]["dependencies"]
    assert (ROOT / "docs/product/payment-provider-strategy.md").is_file()


def test_stablecoin_scope_is_planned_and_certification_bound():
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    for number, phase in enumerate([23, 27, 29, 30, 32], 1):
        req = requirements[f"NXS-STABLE-{number:03d}"]
        assert req["mandatory"]
        assert req["target_phase"] == f"NXS-P{phase:02d}"
    assert "NXS-STABLE-004" in requirements["NXS-CERT-002"]["dependencies"]
    assert (ROOT / "docs/product/stablecoin-settlement.md").is_file()


def test_solo_owner_fleet_scope_is_mandatory_and_certification_bound():
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    phases = {
        p["id"]: p for p in json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    }

    def ancestors(phase):
        return {
            ancestor
            for dependency in phases[phase]["dependencies"]
            for ancestor in {dependency, *ancestors(dependency)}
        }

    owners = [23, 24, 24, 25, 26, 27, 28, 28, 29, 30, 31, 32]
    for number, owner in enumerate(owners, 1):
        req = requirements[f"NXS-FLEET-{number:03d}"]
        assert req["mandatory"]
        assert req["target_phase"] == f"NXS-P{owner:02d}"
        for dependency in req["dependencies"]:
            target = requirements[dependency]["target_phase"]
            assert target == req["target_phase"] or target in ancestors(req["target_phase"])
    assert "NXS-FLEET-010" in requirements["NXS-CERT-002"]["dependencies"]
    assert (ROOT / "docs/product/solo-owner-fleet-operations.md").is_file()
    assert (ROOT / "docs/adr/0106-governed-fleet-and-single-owner-operations.md").is_file()


def test_owner_ai_and_learning_scope_is_certification_bound():
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    phases = {
        p["id"]: p for p in json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    }

    def ancestors(phase):
        return {
            ancestor
            for dependency in phases[phase]["dependencies"]
            for ancestor in {dependency, *ancestors(dependency)}
        }

    for prefix, owners in (
        ("OPS", [23, 23, 24, 24, 25, 25, 26, 27, 28, 29, 30, 31, 32]),
        ("LEARN", [24, 25, 26, 27, 28, 29, 30, 31, 32]),
    ):
        for number, owner in enumerate(owners, 1):
            req = requirements[f"NXS-{prefix}-{number:03d}"]
            assert req["mandatory"]
            assert req["target_phase"] == f"NXS-P{owner:02d}"
            for dependency in req["dependencies"]:
                target = requirements[dependency]["target_phase"]
                assert target == req["target_phase"] or target in ancestors(req["target_phase"])
    assert {"NXS-OPS-011", "NXS-LEARN-007"} <= set(requirements["NXS-CERT-002"]["dependencies"])
    assert (ROOT / "docs/product/owner-ai-and-continuous-learning.md").is_file()
    assert (ROOT / "docs/adr/0107-owner-ai-support-and-continuous-learning.md").is_file()


def test_free_first_inference_scope_is_certification_bound():
    requirements = {
        r["id"]: r
        for r in json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    }
    phases = {
        p["id"]: p for p in json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    }

    def ancestors(phase):
        return {
            ancestor
            for dependency in phases[phase]["dependencies"]
            for ancestor in {dependency, *ancestors(dependency)}
        }

    for number, owner in enumerate([24, 28, 29, 30, 31, 32], 1):
        req = requirements[f"NXS-INFER-{number:03d}"]
        assert req["mandatory"]
        assert req["target_phase"] == f"NXS-P{owner:02d}"
        for dependency in req["dependencies"]:
            target = requirements[dependency]["target_phase"]
            assert target == req["target_phase"] or target in ancestors(req["target_phase"])
    assert "NXS-INFER-004" in requirements["NXS-CERT-002"]["dependencies"]
    assert (ROOT / "docs/product/free-first-owner-ai-inference.md").is_file()
    assert (ROOT / "docs/adr/0108-free-first-cpu-owner-inference.md").is_file()
