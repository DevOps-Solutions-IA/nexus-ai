# NXS-P25 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Use PostgreSQL authority for recovery, not cache or heartbeat alone. For each owned execution identify original operation ID, lease owner/generation, expiry from DB time, durable dispatch receipt and downstream authority. Claim under row lock or conditional compare-and-set; increment fence; verify before and after external effects; never retry an unknown outcome with a fresh identity. Recovery coordinator requests typed reconciliation from owning domain and records evidence; unresolved effects quarantine or escalate. Reconcile invoices, payments, reservations, fleet plans and support communication through durable receipts. Proposed common lifecycle: discovered -> claimed -> reconciling -> verified/resumable/quarantined; actual per-domain states must preserve existing contracts. For safe remediation bind policy revision, target generation, budget, expiry, cooldown and stop flag; low-risk named action only. Learning creates evidence-bound candidate lessons, offline evaluations and versioned approval; no live weight or code mutation.

## Existing authority inventory

- [src/nexus_ai/agents/service.py](../../../src/nexus_ai/agents/service.py)
- [src/nexus_ai/domain/agents/models.py](../../../src/nexus_ai/domain/agents/models.py)
- [src/nexus_ai/workflows/service.py](../../../src/nexus_ai/workflows/service.py)
- [src/nexus_ai/domain/workflows/repository.py](../../../src/nexus_ai/domain/workflows/repository.py)
- [src/nexus_ai/scheduler/service.py](../../../src/nexus_ai/scheduler/service.py)
- [src/nexus_ai/humans/service.py](../../../src/nexus_ai/humans/service.py)
- [src/nexus_ai/sentinel/service.py](../../../src/nexus_ai/sentinel/service.py)
- [src/nexus_ai/sentinel/policy.py](../../../src/nexus_ai/sentinel/policy.py)
- [src/nexus_ai/integrations/executor.py](../../../src/nexus_ai/integrations/executor.py)
- [src/nexus_ai/infrastructure/event_outbox.py](../../../src/nexus_ai/infrastructure/event_outbox.py)
- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)

## Dependency-ordered implementation packages

### 1. NXS-AGENT-002 — Orphaned agent-turn crash recovery (execution-lease reaping)

Dependencies: NXS-AGENT-001.

Durable, unambiguous execution-lease primitives (execution_owner_id, lease_expires_at on ai_agent_turns, established by NXS-P13 audit corrective #6) enable a future recovery mechanism to safely reap orphaned RUNNING agent turns after a worker crash, without ambiguity about whether a legitimate worker could still be executing. NXS-P13 establishes and persists these primitives only; it performs no autonomous reaping itself (deferred here). Promoted to mandatory by audit corrective #7: an orphaned RUNNING turn causing PERMANENT session unavailability (AgentBusyError forever, no recovery path) is a genuine production resilience gap, not optional. NXS-P25 cannot reach READY/GO without validating this requirement, and NXS-P30 (Backend Certification) cannot certify backend production readiness while it remains unvalidated.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-HUMAN-002 — Stale assignment/lease recovery and downstream reconciliation

Dependencies: NXS-HUMAN-001.

Recover orphaned human assignments with capacity/ownership fencing, privileged authorization and downstream reconciliation; no duplicate ambiguous send or unauthorized takeover.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-RES-002 — Failure resilience

Dependencies: NXS-OBS-002.

The platform tolerates dependency and cell failures with tested degradation and recovery.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-SRE-002 — Sentinel ambiguous execution reconciliation

Dependencies: NXS-SRE-001.

Authorized reconciliation of Sentinel ambiguous execution preserves P20 risk, approval, lease/generation and downstream boundaries; no automatic new-identity retry.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-WF-002 — Orphaned workflow recovery and ambiguous-effect reconciliation

Dependencies: NXS-WF-001.

Bounded PostgreSQL-authoritative orphan recovery and stale-worker fencing reconcile ambiguous P08/P13 effects through owning subsystems without fresh automatic operation identities.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-SCHED-002 — Stale scheduler claim recovery / ambiguous dispatch reconciliation

Dependencies: NXS-SCHED-001, NXS-WF-002.

Bounded stale scheduler claim recovery and ambiguous P14 dispatch reconciliation preserve owner/token fencing and one logical workflow-start identity.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-RES-003 — Cross-subsystem recovery authority

Dependencies: NXS-AGENT-002, NXS-WF-002, NXS-SCHED-002, NXS-HUMAN-002, NXS-SRE-002.

Registered bounded cross-subsystem recovery coordinates P13/P14/P15/P17/P20 authority, evidence and fencing without shell/SQL/provider bypass or duplicate effects.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-COM-009 — Commercial recovery and exactly-once logical effects

Dependencies: NXS-COM-008, NXS-RES-003.

Recover interrupted meter ingestion, quota reservations, renewals, invoice finalization, payment callbacks and provider ambiguity with durable identity, fencing and reconciliation. Never double bill or blindly retry external financial effects; define bounded degraded mode and fail-closed authorization.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-FLEET-004 — Durable fleet lifecycle and exception recovery

Dependencies: NXS-FLEET-003, NXS-SRE-002, NXS-RES-003.

Specify provider-neutral typed job state machine for plan/reserve/approve/apply/reconcile/verify/admit/rollback or quarantine, using mock adapters until authorized deployment. Persist idempotency, fencing, leases, quotas and operation receipts; ambiguous provider create/delete never blindly retried. Separate shared-service expansion, Cell resource expansion and new tenant provisioning. Pause admission safely if control/data dependencies fail. No automatic cross-Cell tenant movement, infrastructure deletion or unbounded remediation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-MKT-004 — Market and provider policy continuity

Dependencies: NXS-MKT-002, NXS-MKT-003, NXS-COM-009.

Recover commercial and market eligibility state and provider outages without bypassing consent, jurisdiction, channel policy or original execution identity. Stale or unavailable authorization fails closed for new external effects; reconcile in-flight ambiguous work. Provider substitution requires separately verified eligibility and no implicit data transfer.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 11. NXS-OPS-005 — Policy-governed autonomous remediation workflow

Dependencies: NXS-OPS-003, NXS-FLEET-004, NXS-SRE-002, NXS-RES-003.

Implement a durable structured operations lifecycle for diagnosis, proposal, policy authorization, execution, reconciliation, verification, rollback or escalation. Typed allowlisted handlers retain their domain authority; use synthetic adapters until P32 admission. Autonomously execute only named preapproved low-risk reversible actions with preconditions, target generation, verified budget, rate/concurrency limits, cooldown and stop switch. Missing facts, ambiguous outcomes, repeated failures or exceeded scope stop and escalate; no unbounded retries or new authority from prompts. Infrastructure provisioning remains owned by the dedicated fleet provisioner; material change and spending require owner approval.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 12. NXS-PAY-004 — Payment recovery and provider continuity

Dependencies: NXS-PAY-003, NXS-COM-009.

Reconcile ambiguous charges and settlement via authenticated authoritative receipts; no cross-provider retry until outcome resolved, no duplicate debit, no token reuse outside consent or provider boundary. Preserve invoice, mandate and payment identities; use controlled manual bank transfer fallback and explicit customer reauthorization when necessary. Preserve stablecoin payment intent and chain receipt through outages and finality changes; no second credit or unsafe replay.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 13. NXS-OPS-006 — Feedback-driven engineering correction pipeline

Dependencies: NXS-OPS-004, NXS-OPS-005.

Define durable issue reproduction, triage, regression-test proposal, isolated engineering change proposal, evidence and owner review workflow; deduplicate requests and link resulting release. Coding automation may propose patches in isolated branches/sandboxes only through separately authorized engineering workflow, with least privilege and synthetic/redacted fixtures. No live source editing, self-modification, bypassing gates, approval of own changes, autonomous main merge, production deployment, new tools or policy expansion. Existing Git/NXS phase authority remains binding; unresolved or nonreproducible feedback gets honest status and escalation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 14. NXS-LEARN-002 — Continuous improvement and controlled learning pipeline

Dependencies: NXS-LEARN-001, NXS-OPS-006.

Automate collection, deduplication, sanitization, candidate lesson creation, reproduction, offline evaluation and recommendation from verified incidents and authorized feedback. Update approved knowledge through versioned policies, with automatic promotion only for separately certified low-risk evidence-bound knowledge classes; uncertain lessons require review. Optional offline fine-tuning or adapter training on authorized minimized curated datasets with provenance, licensing, held-out evaluation and versioned artifacts. No unreviewed online weight updates, recursive self-modification, self-approved code/policy changes or promotion solely from self-generated labels. Preserve rollback and compare to previous baseline.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Use aligned real DB races, killed workers, stale fences, crash before/after dispatch, provider timeout with unknown outcome, duplicate recovery request, lost reservation, stop flag and malicious feedback. Assert one logical effect, no stale worker write, no unauthorized retry or unverified success. Resolve each of five phase-owned recovery obligations separately with actual evidence.

Owned deferred obligations: NXS-DEFER-AGENT-001, NXS-DEFER-WORKFLOW-001, NXS-DEFER-SCHEDULER-001, NXS-DEFER-HUMAN-001, NXS-DEFER-SENTINEL-001. Verify latest authority before execution.

## Exit

All 14 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
