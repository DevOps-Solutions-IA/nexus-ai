# NXS-P29 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Create disposable fault campaign with immutable run ID, baseline snapshot, named failure injection, expected invariant, time bound, cleanup and measured outcome. Inject at actual domain boundary; never disrupt production or create real external charges. Exercise loss of dependency, stale owner, lease overlap, failed restore, partial settlement, provider ambiguity, wrong network/asset, reorg and stale consent. Preserve financial and domain identities; no implicit cross-Cell reassignment. Fleet jobs quarantine ambiguous create and keep previously admitted placements. Inference failures cannot starve authoritative services or grant privileges: bounded queue, cancellation, invalid output rejection, retrieval revocation and deterministic fallback. Compare held-out model results to approved baseline; keep poisoned data quarantined.

## Existing authority inventory

- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)
- [src/nexus_ai/infrastructure/event_outbox.py](../../../src/nexus_ai/infrastructure/event_outbox.py)
- [src/nexus_ai/domain/workflows/repository.py](../../../src/nexus_ai/domain/workflows/repository.py)
- [src/nexus_ai/scheduler/service.py](../../../src/nexus_ai/scheduler/service.py)
- [src/nexus_ai/sentinel/service.py](../../../src/nexus_ai/sentinel/service.py)
- [src/nexus_ai/compliance/service.py](../../../src/nexus_ai/compliance/service.py)
- [src/nexus_ai/audit/repository.py](../../../src/nexus_ai/audit/repository.py)
- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)

## Dependency-ordered implementation packages

### 1. NXS-CHAOS-001 — Controlled fault-injection certification

Dependencies: NXS-RES-003, NXS-CAP-003.

Disposable-environment fault injection proves documented safety, degradation, authority fencing and bounded recovery without destructive production testing.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-FAILOVER-001 — Failover/recovery certification

Dependencies: NXS-CHAOS-001, NXS-DR-001.

Certify failure/restoration against declared objectives with split-brain, lease, stale-owner, ambiguity and backup/restore proofs; no blind effect replay.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-COM-013 — Commercial fault-injection and recovery

Dependencies: NXS-COM-010, NXS-COM-012, NXS-FAILOVER-001.

Inject duplicate/delayed/out-of-order events, provider outages, cell and database failure, crashes at reservation/settlement and invoice/payment boundaries. Prove no unauthorized access, lost committed ledger events, double charge or unsafe replay, and measured recovery against objectives.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-FLEET-009 — Fleet provisioning and control-plane fault certification

Dependencies: NXS-FLEET-006, NXS-FLEET-008, NXS-CHAOS-001, NXS-FAILOVER-001.

Exercise synthetic provider and isolated lab plans including duplicate requests, stale approval, quota exhaustion, unexpected cost, partial node bootstrap, failed attestation, ambiguous create, shared database/cache/message/edge failure, saturation and owner offline. Verify no unapproved expense, no duplicate node/tenant, no arbitrary credentials, existing placements preserved, quarantine and recovery. Native performance evidence distinct from emulation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-MKT-009 — Market-specific fault and policy continuity tests

Dependencies: NXS-MKT-005, NXS-MKT-008, NXS-COM-013.

In disposable environments prove no unapproved routing, duplicate charges, unauthorized contact or loss of policy provenance during provider/network failures, stale config, jurisdiction change, consent revocation, restore or retries. Preserve recovery evidence and approved region restrictions.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-OPS-010 — Adversarial operations and support fault certification

Dependencies: NXS-OPS-006, NXS-OPS-008, NXS-OPS-009, NXS-FLEET-009.

Test malicious feedback, prompt injection, cross-tenant leakage, false diagnosis, stale approval, unknown action, model outage, repeated remediation, conflicting jobs, partial external effect, quota exhaustion and owner offline. Prove deny-by-default, verified rollback or safe quarantine, no duplicate customer messages, no unapproved spend, no self-authorized patch/deploy, preserved customer data and truthful customer updates. Use synthetic data and isolated lab.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-LEARN-006 — Learning evaluation and poisoning resilience

Dependencies: NXS-LEARN-004, NXS-LEARN-005, NXS-OPS-010.

Test held-out and adversarial cases, poisoned feedback, outdated runbooks, conflicting labels, cross-tenant memorization/leakage, unauthorized model promotion, eval gaming, degraded performance, rollback and model outage. Require no regression of mandatory safety and correctness gates; compare candidate to baseline with independent verification of resolution and no train/test leakage. No live customer data or production weight updates in certification.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-PAY-008 — Payment fault and duplicate-charge protection

Dependencies: NXS-PAY-005, NXS-PAY-007, NXS-MKT-009.

Test duplicated and out-of-order webhooks, charge timeout, processor outage, renewal races, chargebacks, refunds, stale price/consent and payout mismatch in sandbox; prove reconciliation and no duplicate charge or unsafe provider failover.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-INFER-003 — Constrained inference degradation and trust certification

Dependencies: NXS-INFER-002, NXS-LEARN-006, NXS-OPS-010.

Prove bounded inference under memory/CPU exhaustion, queue saturation, timeouts, corrupted or incompatible GGUF, invalid structured output, model outage, prompt injection, stale retrieval, cross-tenant access attempts and unavailable free quota. Never authorize actions via model output alone; protect critical services, cancel safely, use deterministic/manual fallback, no duplicate effects or automatic paid routing. Test native runtime compatibility separately from QEMU functional evidence.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-STABLE-003 — Stablecoin finality and reconciliation

Dependencies: NXS-STABLE-002, NXS-PAY-008.

Test synthetic transfers, failed RPC, reorg/finality, duplicate event, spoofed token/network, amount/precision, wrong destination, late/partial/overpayment, issuer freeze/depeg and unavailable screening. Reconcile authoritative receipt and invoice exactly once logically; no irreversible live transaction in tests. Demonstrate recovery and key/treasury procedures with test fixtures; no auto refund to unverified address.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

For each fault assert persisted effects and exact recovery, not only HTTP result. Verify isolation, no duplicate charge/send/node, no unapproved spend, no privilege escalation, no data loss beyond approved RPO, no silent placement change and correct rollback/quarantine. Preserve all fault and recovery timestamps and evidence.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 10 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
