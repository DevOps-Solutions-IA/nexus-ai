# NXS-P25 — Resilience

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P25.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P25-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Recovery of existing execution authorities

Requirements: NXS-RES-002, NXS-AGENT-002, NXS-WF-002, NXS-SCHED-002, NXS-HUMAN-002, NXS-SRE-002, NXS-RES-003.

Implement: Resolve existing recovery obligations with durable leases, fences, original idempotency identity, explicit downstream reconciliation and bounded retries; preserve P08/P13/P14/P15/P17/P20 authority; do not blindly replay ambiguous effects.

Acceptance: Real PostgreSQL concurrent takeover, stale owner rejection, crash before/after dispatch, ambiguous provider result, failure/restore of dependencies.

Canonical requirements:
- NXS-RES-002: Failure resilience
- NXS-AGENT-002: Orphaned agent-turn crash recovery (execution-lease reaping)
- NXS-WF-002: Orphaned workflow recovery and ambiguous-effect reconciliation
- NXS-SCHED-002: Stale scheduler claim recovery / ambiguous dispatch reconciliation
- NXS-HUMAN-002: Stale assignment/lease recovery and downstream reconciliation
- NXS-SRE-002: Sentinel ambiguous execution reconciliation
- NXS-RES-003: Cross-subsystem recovery authority

### Step 2: Commercial and fleet continuity

Requirements: NXS-COM-009, NXS-MKT-004, NXS-PAY-004, NXS-FLEET-004.

Implement: Persist state machines for billing/provider and fleet jobs; reserve, approve, apply, reconcile, verify and admit using typed mock adapters; no live paid resource, destructive rollback or tenant reassignment.

Acceptance: Duplicate webhook/create, provider timeout, changed policy, partial bootstrap and quarantined ambiguous effects; no duplicate charge or node.

Canonical requirements:
- NXS-COM-009: Commercial recovery and exactly-once logical effects
- NXS-MKT-004: Market and provider policy continuity
- NXS-PAY-004: Payment recovery and provider continuity
- NXS-FLEET-004: Durable fleet lifecycle and exception recovery

### Step 3: Bounded remediation and learning

Requirements: NXS-OPS-005, NXS-OPS-006, NXS-LEARN-002.

Implement: Create policy-governed workflow over existing typed executors; feedback -> reproducible issue -> isolated correction proposal/test -> verified lesson -> offline evaluation; low-risk preapproved action classes only, no autonomous merge/deploy or online weight mutation.

Acceptance: Scope/approval expiry, cooldown/kill switch, repeated failure escalation, malicious feedback, no own approval, versioned lesson rollback and preserved manual operation.

Canonical requirements:
- NXS-OPS-005: Policy-governed autonomous remediation workflow
- NXS-OPS-006: Feedback-driven engineering correction pipeline
- NXS-LEARN-002: Continuous improvement and controlled learning pipeline

## Reference contracts

- [nxs-p14-workflow-engine-design](../nxs-p14-workflow-engine-design.md)
- [nxs-p15-scheduler-design](../nxs-p15-scheduler-design.md)
- [nxs-p17-human-agent-operations-design](../nxs-p17-human-agent-operations-design.md)
- [nxs-p20-sentinel-design](../nxs-p20-sentinel-design.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P25. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
