# NXS-P29 — Chaos and Failover Certification

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P29.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P29-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Cross-system chaos and recovery

Requirements: NXS-CHAOS-001, NXS-FAILOVER-001, NXS-COM-013, NXS-MKT-009, NXS-PAY-008, NXS-STABLE-003.

Implement: Inject controlled dependency/Cell, network, data and provider failures in isolated lab; apply P25/P26 recovery and P27 controls; verify stable payment/settlement identity, no unapproved failover or cross-Cell reassignment.

Acceptance: Fault matrix with actual recovery, RPO/RTO and reconciliation, duplicate-charge/finality protection, no tenant leakage, no destructive action.

Canonical requirements:
- NXS-CHAOS-001: Controlled fault-injection certification
- NXS-FAILOVER-001: Failover/recovery certification
- NXS-COM-013: Commercial fault-injection and recovery
- NXS-MKT-009: Market-specific fault and policy continuity tests
- NXS-PAY-008: Payment fault and duplicate-charge protection
- NXS-STABLE-003: Stablecoin finality and reconciliation

### Step 2: Fleet, owner AI and learning failures

Requirements: NXS-FLEET-009, NXS-OPS-010, NXS-LEARN-006, NXS-INFER-003.

Implement: Exercise ambiguous provisioning, quota, false diagnosis, poisoned knowledge, model OOM/timeout/corrupt weights, stale approvals, owner offline, conflicting actions. Preserve authoritative services and verify quarantine/fallback/rollback.

Acceptance: No unauthorized effect, cost, data access, code merge, model promotion or duplicate reply. Native performance distinct from emulation; held-out model regressions block.

Canonical requirements:
- NXS-FLEET-009: Fleet provisioning and control-plane fault certification
- NXS-OPS-010: Adversarial operations and support fault certification
- NXS-LEARN-006: Learning evaluation and poisoning resilience
- NXS-INFER-003: Constrained inference degradation and trust certification

## Reference contracts

- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P29. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
