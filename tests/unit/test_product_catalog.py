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
