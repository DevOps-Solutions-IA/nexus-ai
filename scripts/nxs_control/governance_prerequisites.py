"""Test-based prerequisites, explicitly not authority to execute or close a phase."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from scripts.nxs_control.core import ControlError, load_json
from scripts.nxs_control.family_assessments import reconcile_families

LIFECYCLE = "tests/unit/test_lifecycle.py::"
HARDENING = "tests/unit/test_governance_hardening.py::"
CUSTODY = "tests/unit/test_worker_custody.py::"
POLICY = "tests/unit/test_github_governance_policy.py::"

REQUIRED_CASES = {
    "execution_guard": (
        LIFECYCLE + "test_scenario_3_invalid_dependency_blocks",
        LIFECYCLE + "test_scenario_8_conflicting_active_phase",
        LIFECYCLE + "test_scenario_12_future_phase_unmet_dependency",
        HARDENING + "test_later_dependency_qualified_phase_cannot_skip_next",
        HARDENING + "test_skip_cli_fails_before_any_mutation",
    ),
    "generic_phase_start": (
        LIFECYCLE + "test_scenario_1_and_2_start_p01",
        LIFECYCLE + "test_scenario_6_p02_then_p03",
        LIFECYCLE + "test_scenario_10_ready_restart_blocked",
        HARDENING + "test_active_continuation_is_guarded_idempotent",
    ),
    "generic_closure": (
        LIFECYCLE + "test_scenario_4_closure",
        LIFECYCLE + "test_scenario_6_p02_then_p03",
        LIFECYCLE + "test_close_rejects_missing_commit",
        HARDENING + "test_p30_guard_and_close_block_unresolved_production_obligations",
    ),
    "generic_next_phase": (
        LIFECYCLE + "test_scenario_5_next_phase_is_p02",
        LIFECYCLE + "test_scenario_13_deterministic_selection",
        LIFECYCLE + "test_phase_order_cli_is_deterministic_registry_order",
        HARDENING + "test_later_dependency_qualified_phase_cannot_skip_next",
    ),
    "execution_lock": (
        LIFECYCLE + "test_scenario_9_stale_lock_controlled_recovery",
        LIFECYCLE + "test_lock_cli_and_status",
        CUSTODY + "test_live_worker_blocks_suspension",
        CUSTODY + "test_inherited_fd_survives_supervisor_exit",
        CUSTODY + "test_exclusive_prevents_new_worker",
        CUSTODY + "test_gate_cannot_start_during_exclusive_custody",
        CUSTODY + "test_repository_lease_is_shared_across_worktrees",
        CUSTODY + "test_nested_cooperating_command_holds_lease",
    ),
    "phase_neutral_ci": (
        LIFECYCLE + "test_scenario_7_no_hardcoded_phase_ids",
        LIFECYCLE + "test_current_phase_falls_back_to_ci_branch_on_detached_head",
        LIFECYCLE + "test_run_guard_infer_phase_still_uses_ci_branch_context",
        POLICY + "test_github_governance_required_checks_are_exact_and_fail_closed",
    ),
}


def verify_prerequisites(capture: Path, xml: Path) -> dict[str, Any]:
    """Reconcile actual XML and all stages; require fixed cases without subset promotion."""
    result = reconcile_families(capture, xml)
    if result["result"] != "PASS":
        raise ControlError("governance prerequisite run incomplete or failed")
    nodes = set(load_json(capture)["collected"])
    gates: dict[str, Any] = {}
    for gate, required in REQUIRED_CASES.items():
        missing = sorted(set(required) - nodes)
        if missing:
            raise ControlError(f"governance prerequisites missing for {gate}: {missing}")
        gates[gate] = {
            "test_prerequisite": "PASS",
            "required_cases": list(required),
            "operational_authority": "PENDING",
        }
    return {
        "scope": "TEST_PREREQUISITES_NOT_OPERATIONAL_AUTHORITY",
        "certification_claim": False,
        "reconciled_cases": result["passed"],
        "gates": gates,
    }
