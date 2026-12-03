# NXS-P30 — Backend Certification

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P30.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P30-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Exact backend readiness

Requirements: NXS-CERT-001, NXS-CERT-002, NXS-COM-014, NXS-MKT-010, NXS-PAY-009, NXS-STABLE-004.

Implement: Reconcile all prior requirements, eight historical blocker obligations and any new blockers; certify exact candidate with full matrix, migration, security, clean-room and exact CI. Confirm commercial, payment, stablecoin and market contracts; do not equate sandbox with live activation.

Acceptance: Requirement-level evidence and immutable commit, independent review where required, no unresolved blockers, all mandatory gates PASS; no fabricated provider certification.

Canonical requirements:
- NXS-CERT-001: Backend production-readiness certification
- NXS-CERT-002: No unresolved production blockers
- NXS-COM-014: Commercial backend production-readiness
- NXS-MKT-010: International commercial control certification
- NXS-PAY-009: Payment backend and fee-policy certification
- NXS-STABLE-004: Stablecoin backend acceptance

### Step 2: Single-owner and inference readiness

Requirements: NXS-FLEET-010, NXS-OPS-011, NXS-LEARN-007, NXS-INFER-004.

Implement: Verify owner workload and API flows, fleet plan/approval, support ticket-to-remedy, verified learning provenance, exact pinned model and native feasible free profile. No model selection without quality and resource proof.

Acceptance: Complete owner operation acceptance, model non-regression, policy/rollback and safety gates; if no model meets envelope, record blocker, keep disabled. Frontend remains separate.

Canonical requirements:
- NXS-FLEET-010: Single-owner operations acceptance
- NXS-OPS-011: Owner-assistant and customer-feedback acceptance
- NXS-LEARN-007: NEXUS learning lifecycle acceptance
- NXS-INFER-004: Free-first Owner AI model acceptance

## Reference contracts

- [commercial-control-plane-roadmap](../commercial-control-plane-roadmap.md)
- [saas-operating-model](../../product/saas-operating-model.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P30. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
