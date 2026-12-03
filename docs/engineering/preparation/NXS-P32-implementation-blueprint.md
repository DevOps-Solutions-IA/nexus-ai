# NXS-P32 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Deploy only approved P31 digest with explicit owner authorization, current topology, actual quota and budget, least privilege, verified backup and independent recovery. Separate bootstrap of shared NEXUS services from Cell and tenant admission. Preflight identity, capacity, region, network, migration and release compatibility; staged apply -> verify -> admit; ambiguous or failed actions quarantine or rollback via approved compensation, never destroy authoritative data blindly. Market/payment/stablecoin enablement default disabled pending current external legal/provider and pilot evidence. AI starts observation/recommendation, activates only certified named actions and measured free CPU profile with stop switch, reauthorization on change and manual fallback. Frontend/public customer launch separate acceptance.

## Existing authority inventory

- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)
- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)
- [src/nexus_ai/cells/service.py](../../../src/nexus_ai/cells/service.py)
- [src/nexus_ai/domain/provisioning/service.py](../../../src/nexus_ai/domain/provisioning/service.py)
- [src/nexus_ai/compliance/service.py](../../../src/nexus_ai/compliance/service.py)
- [src/nexus_ai/audit/platform/producer.py](../../../src/nexus_ai/audit/platform/producer.py)
- [src/nexus_ai/sentinel/policy.py](../../../src/nexus_ai/sentinel/policy.py)

## Dependency-ordered implementation packages

### 1. NXS-DEPLOY-001 — Governed production deployment

Dependencies: NXS-RELEASE-001.

Deploy only a certified immutable P31 release under explicit human authorization, least privilege, validated configuration and staged safety checks.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-DEPLOY-002 — Post-deployment verification and rollback

Dependencies: NXS-DEPLOY-001.

Prove readiness/security/tenant isolation after authorized deployment and documented rollback criteria; preserve failed attempts and actual verification evidence.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-COM-016 — Commercial deployment and operational verification

Dependencies: NXS-COM-015, NXS-DEPLOY-002.

Verify actual deployment with authorized synthetic organizations and sandbox payment flows, usage limits, reconciliation, partner access, audit and alerts. Real customer charging and live provider activation require explicit authorization and applicable jurisdiction/provider compliance, separately verified. Document rollback and financial continuity.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-FLEET-012 — Governed bootstrap and fleet expansion in production

Dependencies: NXS-FLEET-011, NXS-DEPLOY-001, NXS-DEPLOY-002, NXS-COM-016.

Establish initial NEXUS infrastructure through separately authorized bootstrap and external recovery access; then allow dashboard/API-driven plans via certified dedicated provisioner for shared platform services and Cell worker capacity. Bind provider eligibility, actual budget, immutable release, region/network, capacity, health, security and rollback/compensation evidence to each operation. Admit a new Cell or new capacity only after verified readiness; do not silently reassign tenants, replace authoritative data services, delete resources or bypass approvals. No actual deployment during roadmap planning.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-MKT-012 — Controlled market activation and launch admission

Dependencies: NXS-MKT-011, NXS-COM-016.

Keep all countries disabled until explicit owner approval, current local legal/tax/sector review, valid processor and provider terms, tested channels/data routes, measured capacity, approved prices/contracts and sandbox smoke evidence. Bind each market activation to release and policy revisions; support revocation/suspension without data destruction. Public self-service launch additionally requires separately certified frontend, terms and customer acceptance. No obligation to activate all candidate countries.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-OPS-013 — Controlled activation of AI-assisted operations

Dependencies: NXS-OPS-012, NXS-FLEET-012, NXS-DEPLOY-002.

Default observation and recommendation only; enable individually certified routine actions and support automation after explicit owner approval of scope, budget, channel, policy revision, release, verification and rollback. Graduated autonomy with pilot evidence, measurable success and escalation, pause/kill switch and reauthorization upon changes. Keep high-impact and material financial/production decisions owner-gated. No live customers, agent or automated deployment in planning; dashboard release separately certified.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-PAY-011 — Payment provider admission per market

Dependencies: NXS-PAY-010, NXS-MKT-012.

Enable only explicit authorized merchant entity/provider/method/currency pair with accepted KYB, contract, current official/negotiated fee quote, legal and tax approval, PCI scope, tested sandbox, controlled live pilot approval, settlement/reconciliation evidence and rollback. All researched candidates remain disabled until then.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-LEARN-009 — Controlled continuous-learning activation

Dependencies: NXS-LEARN-008, NXS-OPS-013.

Enable approved learning collection and verified knowledge updates progressively with measured pilot outcomes, privacy and budget policy, drift monitoring and stop switch. Optional candidate training remains isolated; production promotion requires explicit owner authorization, evaluation and staged rollout with rollback. Dashboard shows lessons, sources, evidence, versions, evals, costs and exceptions. No self-authorization, autonomous production code modification or automatic payment/provider activation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-STABLE-005 — Controlled stablecoin method activation

Dependencies: NXS-STABLE-004, NXS-PAY-011.

Default disabled. Activate only approved entity, market, native issuer asset/network, legal/accounting and sanctions review, treasury custody/segregated signer, verified receiving destination, measured fee and off-ramp cost, finality policy and explicit authorized pilot; release documentation and emergency suspension required. Never hold customer funds or offer conversion/withdrawal services.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-INFER-006 — Authorized free-first inference activation

Dependencies: NXS-INFER-005, NXS-LEARN-009, NXS-FLEET-012.

Activate only after actual provider quota/terms, measured headroom, pinned release, internal authenticated access, owner approval and health/budget checks. Shared services and existing Cells take priority; use isolated inference resource envelope and admission, one active model initially, limited queue, bounded context and explicit disable/rollback. Free-only by default; no GPU procurement, automatic paid fallback or unapproved egress. Dashboard exposes model, memory, latency, quota, costs, queue, evidence and kill switch. If no eligible node meets measured requirements, remain disabled with manual/deterministic operations; do not promise zero total business cost.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Run actual authorized pre/post health, migration, isolation, synthetic tenant and sandbox reconciliation smoke, rollback/recovery and controlled pilot evidence. Verify no unapproved spend, tenant move, real customer charge or market activation. Reject unavailable capacity, unknown provider cost, stale approval or failed attestation. Keep previous release and logs.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 10 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
