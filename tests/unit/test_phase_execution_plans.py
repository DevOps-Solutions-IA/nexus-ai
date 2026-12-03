"""The permanent agent handoff must preserve phase scope and required gates."""

import json
import re
from pathlib import Path

from scripts.nxs_start.__main__ import _DEFAULT_GATES

ROOT = Path(__file__).parents[2]
PLANS = ROOT / "docs/engineering/phase-plans"


def test_phase_index_and_manifests_cover_all_registered_phases():
    phases = json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    index = (PLANS / "README.md").read_text()
    for phase in phases:
        phase_id = phase["id"]
        assert f"| {phase_id} |" in index
        manifest = json.loads((ROOT / f".nxs/phases/{phase_id}.json").read_text())
        assert manifest["id"] == phase_id
        assert manifest["branch"] == phase["branch"]
        assert manifest["dependencies"] == phase["dependencies"]
        assert manifest["status"] == phase["status"]
        assert manifest["decision"] == phase["decision"]


def test_future_execution_plans_cover_every_mandatory_requirement():
    phases = json.loads((ROOT / ".nxs/phase-registry.json").read_text())["phases"]
    requirements = json.loads((ROOT / ".nxs/requirements.json").read_text())["requirements"]
    for phase in phases:
        phase_id = phase["id"]
        if int(phase_id[-2:]) < 23:
            continue
        guide = (PLANS / f"{phase_id}.md").read_text()
        expected = {
            r["id"] for r in requirements if r["mandatory"] and r["target_phase"] == phase_id
        }
        mapped = [
            requirement
            for line in guide.splitlines()
            if line.startswith("Requirements: ")
            for requirement in re.findall(r"NXS-[A-Z]+-[0-9]{3}", line)
        ]
        assert len(mapped) == len(set(mapped))
        assert set(mapped) == expected
        assert guide.count("Implement: ") == guide.count("Acceptance: ") > 0
        manifest = json.loads((ROOT / f".nxs/phases/{phase_id}.json").read_text())
        assert set(manifest["requirements_implemented"]) == expected
        assert set(_DEFAULT_GATES) <= set(manifest["mandatory_gates"])
        for ref in re.findall(r"\]\(([^)]+)\)", guide):
            assert (PLANS / ref).is_file(), ref


def test_agent_entrypoints_require_shared_memory_and_phase_plans():
    for file in ("AGENTS.md", "CLAUDE.md", ".github/copilot-instructions.md"):
        content = (ROOT / file).read_text()
        assert "agent-continuity.md" in content
        assert "phase-plans/README.md" in content
    assert (PLANS / "NXS-P22.md").is_file()
