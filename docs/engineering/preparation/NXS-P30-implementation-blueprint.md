# NXS-P30 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Freeze candidate and requirements inventory; reconcile each mandatory requirement to owning phase implementation commit and acceptance evidence, including all eight historical obligations and new blockers. Verify exact-head full regression, security, clean-room, native capacity, recovery and cross-domain tests. Certify end-to-end commercial and tenant/partner boundaries, single-owner operations, support-to-resolution lineage and model/knowledge safety. Distinguish technical backend acceptance from jurisdiction/provider/frontend or live market approval. No model profile that fails quality, free-resource or safety acceptance may be enabled. Record unresolved blocker rather than waive required scope. Bind final acceptance to candidate and independent review, then official two-commit closure.

## Existing authority inventory

- [src/nexus_ai/audit/repository.py](../../../src/nexus_ai/audit/repository.py)
- [src/nexus_ai/audit/platform/producer.py](../../../src/nexus_ai/audit/platform/producer.py)
- [src/nexus_ai/compliance/service.py](../../../src/nexus_ai/compliance/service.py)
- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)
- [src/nexus_ai/domain/auth/rbac.py](../../../src/nexus_ai/domain/auth/rbac.py)
- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)

## Dependency-ordered implementation packages

### 1. NXS-CERT-001 — Backend production-readiness certification

Dependencies: NXS-AUDIT-002, NXS-SEC-004, NXS-SUPPLY-001, NXS-FAILOVER-001.

Bind cross-phase regression, security, audit, capacity and recovery evidence to an immutable backend candidate. P22 READY/GO is mandatory; this does not authorize deployment or statutory certification.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-COM-014 — Commercial backend production-readiness

Dependencies: NXS-COM-007, NXS-COM-011, NXS-COM-013, NXS-CERT-001.

Bind complete commercial acceptance, tenant and partner isolation, contract tests, pricing reproducibility, reconciliation, security, load and recovery to exact certified commit. All mandatory commercial requirements validated; no frontend, statutory invoicing or live provider certification implied.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-MKT-010 — International commercial control certification

Dependencies: NXS-MKT-007, NXS-MKT-009, NXS-COM-014.

Bind all international control implementations and negative tests to exact certified backend candidate; require complete market policy provenance, quote/ledger reconciliation, provider boundary and privacy/recovery evidence. Technical certification is not statutory compliance or approval to sell; individual markets may remain disabled pending external evidence.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-PAY-009 — Payment backend and fee-policy certification

Dependencies: NXS-PAY-006, NXS-PAY-008, NXS-MKT-010.

Require exact candidate evidence for quote arithmetic, total disclosure, prohibited surcharge rejection, mandate lifecycle, provider-independent ledger and compliance gate; no live processing or statutory approval implied.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-FLEET-010 — Single-owner operations acceptance

Dependencies: NXS-FLEET-009, NXS-PAY-009, NXS-MKT-010, NXS-COM-014.

Certify exact backend for routine commercial and technical operations via bounded APIs and exception workflows; test customer self-service, provisioning plans, approval/denial, inventory and audit, alerts, recovery and measured operator workload under defined scenarios. Record limits requiring human/external specialist coverage; no guarantee of zero-touch operation or 24/7 human SLA. Frontend certification and live provider admission remain separate.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-STABLE-004 — Stablecoin backend acceptance

Dependencies: NXS-STABLE-003, NXS-PAY-009.

Bind exact candidate to stablecoin receipt integrity, treasury and policy boundaries, net cost calculations, accounting/reconciliation and synthetic fault evidence. Technical certification does not authorize live assets, wallets, markets or funds.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-OPS-011 — Owner-assistant and customer-feedback acceptance

Dependencies: NXS-OPS-010, NXS-FLEET-010, NXS-AUDIT-002.

Bind exact backend candidate to owner assistant API, support and feedback lifecycle, automation policy, domain isolation, verification evidence, fault tests and measured single-owner workload. Require trace from ticket to verified remedy, audit and communication. Distinguish backend contract certification, separately tested frontend and authorized live automation. No claim of full autonomy or replacement of independent review.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-LEARN-007 — NEXUS learning lifecycle acceptance

Dependencies: NXS-LEARN-006, NXS-OPS-011.

Bind exact candidate to verified knowledge lifecycle, dataset and evaluation provenance, evidence-grounded learning, approval and rollback. Certify learning workflow and measurable improvement without requiring training a foundation model; optional fine-tune only if justified and supported. No claims of unsupervised self-training, guaranteed improvement or unrestricted autonomy.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-INFER-004 — Free-first Owner AI model acceptance

Dependencies: NXS-INFER-003, NXS-LEARN-007, NXS-OPS-011.

Bind chosen model, exact weight/quantization hash, runtime and measured profile to held-out correctness, security, resource and cost evidence. Require a CPU-only no-cost feasible acceptance profile for proposed default deployment; if none passes, record blocker and retain disabled inference/manual operations rather than claim readiness. Owner must approve model promotion and any change of resource or paid policy. No claim of live training, guaranteed speed or parity with larger models.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-CERT-002 — No unresolved production blockers

Dependencies: NXS-CERT-001, NXS-AGENT-002, NXS-RES-003, NXS-COM-014, NXS-MKT-010, NXS-PAY-009, NXS-STABLE-004, NXS-FLEET-010, NXS-OPS-011, NXS-LEARN-007, NXS-INFER-004.

Backend Certification cannot reach READY/GO while production blockers remain unresolved. Every resolution binds completed owning-phase implementation and proof in the deferred-obligations authority.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Check every owning-phase evidence identity, fresh scans, migration/rollback rehearsals, native benchmark evidence, fault matrix and exact CI. No missing mandatory gate, unresolved production blocker or fabricated legal/provider approval. Report actual operator effort and model limits.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 10 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
