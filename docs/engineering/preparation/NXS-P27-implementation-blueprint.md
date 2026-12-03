# NXS-P27 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Build explicit trust matrix principal -> operation -> tenant/platform scope -> policy -> executor -> credentials -> audit. Keep model, browser and general worker without direct credentials. Credential references resolved only inside typed adapters; enforce expiry and purpose. Add market-specific policy applicability and current evidence with effective dates, consent, revocation, region/processor restrictions and independent legal review. Unknown denies new effects. Price, payment, refund, stablecoin receipt and financial adjustments use exact immutable approved revisions and separately authorized grants; no custody or signer keys in application. Owner AI input is untrusted, structured output revalidated at executor, training datasets require rights/minimization/provenance, promotions independently governed. Preserve prior isolation, race and SIP negative cases. Recheck pinned artifacts, SBOM, dependency and image advisories against exact candidate.

## Existing authority inventory

- [src/nexus_ai/domain/auth/rbac.py](../../../src/nexus_ai/domain/auth/rbac.py)
- [src/nexus_ai/domain/auth/administration.py](../../../src/nexus_ai/domain/auth/administration.py)
- [src/nexus_ai/api/auth_deps.py](../../../src/nexus_ai/api/auth_deps.py)
- [src/nexus_ai/compliance/service.py](../../../src/nexus_ai/compliance/service.py)
- [src/nexus_ai/integrations/executor.py](../../../src/nexus_ai/integrations/executor.py)
- [src/nexus_ai/tools/service.py](../../../src/nexus_ai/tools/service.py)
- [src/nexus_ai/sentinel/policy.py](../../../src/nexus_ai/sentinel/policy.py)
- [src/nexus_ai/audit/platform/producer.py](../../../src/nexus_ai/audit/platform/producer.py)
- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)

## Dependency-ordered implementation packages

### 1. NXS-SEC-002 — Credential broker isolation

Dependencies: NXS-TOOL-001.

Language models never receive direct external service credentials or unrestricted secret access.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-SUPPLY-001 — Software supply-chain integrity

Dependencies: NXS-CICD-001.

Prove pinned reproducible dependency/image provenance, secret scanning and fresh candidate vulnerability certification. New direct/transitive disclosures invalidate prior clearance and block closure; never suppress to manufacture green.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-SEC-004 — Production security hardening

Dependencies: NXS-SEC-002, NXS-AUTH-006, NXS-SRE-001, NXS-AUDIT-002.

Certify tenant/platform isolation, RBAC, credentials, resource bounds and semantic concurrency synchronization across P00-P22. Diagnose SIP timing instability without weaker gates and resolve owned obligations with executable evidence.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-COM-011 — Commercial authority and fraud-resistance certification

Dependencies: NXS-COM-009, NXS-SEC-004.

Certify platform/tenant/partner authority, forced RLS, least privilege, price/discount tamper resistance, webhook authenticity and replay resistance, concurrency-safe quotas, privacy and credential isolation. No model-generated price or authorization; segregate approvals for financial adjustments.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-FLEET-006 — Infrastructure execution and owner approval boundary

Dependencies: NXS-FLEET-005, NXS-SEC-002, NXS-SEC-004.

Separate control plane proposal from dedicated provisioner identity. Source-registered typed provider adapters, least privilege, scoped short-lived credentials via broker, provider/account/region/architecture allowlist, immutable plan hash with cost/expiry and explicit owner step-up approval for paid resources, deployments, security changes and high-impact operations. No raw shell, arbitrary API or secrets for Sentinel/model/browser. No fabricated second reviewer: independent review required when policy demands; single-owner recovery and external specialist escalation documented.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-MKT-006 — Versioned jurisdiction policy enforcement

Dependencies: NXS-MKT-002, NXS-MKT-004, NXS-COM-011, NXS-COMP-001.

Extend P21 compliance authority with reviewed versioned policies for contracting entity, organization/recipient jurisdiction, channel, purpose, sector, consent/revocation, suppression lists, time zone and permitted windows, AI disclosure, recording, lawful processing and cross-border routing. Re-evaluate at authoritative side-effect boundaries including scheduled work, agents, tools and partner operations; unknown or conflicting applicability denies or requires human resolution. Models and plan selection cannot grant legal authority. Require negative tests, provenance, effective dates, expiry and audit; legal review is independent.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-MKT-007 — Privacy operations and provider due diligence

Dependencies: NXS-MKT-006, NXS-MKT-005.

Implement authorized data-subject request workflows, access/export/correction/deletion/retention with tenant isolation, legal holds and auditable outcomes. Maintain approved subprocessors, purpose/region restrictions, data maps, sector risk classification, security incident escalation and provider contracts. No automatic activation of sensitive or regulated uses; legal/privacy review and provider terms precede each market.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-OPS-008 — AI operations trust boundary and progressive autonomy

Dependencies: NXS-OPS-007, NXS-FLEET-006, NXS-SEC-002, NXS-SEC-004, NXS-MKT-007.

Certify separate assistant and executor identities, bounded retrieval and tools, tenant authorization, input provenance, prompt-injection resistance including tickets/attachments/logs, secret isolation, safe output and immutable audit. Treat customer content and model output as untrusted data, never execution instructions. Version action risk classes, explicit owner approvals and kill switches; no autonomous financial exceptions, material provisioning/spend, credentials, security policy, legal decisions, destructive mutations or production releases. New action categories require independent review where mandated, regression/fault tests and explicit activation. Never self-grant privileges or disable safeguards.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-PAY-006 — Acquirer and payment compliance approval

Dependencies: NXS-PAY-005, NXS-MKT-007.

Require per-entity provider KYB/KYC/beneficial-owner approval, bank/settlement eligibility, accurate business and MCC description, restricted-sector and sanctions review, provider licensing/contract and privacy/PCI evidence, current surcharge law and scheme rules, recurring consent, SCA/3DS where applicable, refund/chargeback terms and audit. Hosted checkout reduces but does not eliminate PCI obligations; confirm SAQ scope with acquirer. NEXUS sells its own SaaS, not custody or third-party merchant processing; reseller collection or split payouts require separate approved legal/architecture scope.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-LEARN-004 — Learning privacy and model promotion authority

Dependencies: NXS-LEARN-003, NXS-OPS-008.

Enforce input trust classification, poison and injection resistance, rights and purpose checks, data minimization, tenant isolation, secret/PII screening, dataset lineage, training isolation, artifact integrity and promotion authorization. Model never controls its own permissions, evaluation criteria, approval policy or execution boundaries. No customer-data training absent separate lawful authorization and approved dataset; consent alone is not a blanket permission. Require explicit owner approval for production model/adapter changes and new training purpose or paid training; independently reviewed where governance requires.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 11. NXS-STABLE-002 — Stablecoin treasury and jurisdiction eligibility

Dependencies: NXS-STABLE-001, NXS-PAY-006, NXS-MKT-007.

Require legal review of own-account merchant acceptance, sanctions/AML and risk-based source screening, issuer restrictions, permitted asset/network/market, tax/accounting, approved off-ramp, treasury key segregation and dual-control signing/refunds. Reject unknown/high-risk payments into review; no automatic service activation before verified settlement and compliance approval. Never put private keys in API/runtime/model; no evasion of issuer freezes or restrictions. UAE USD stablecoins disabled absent affirmative legal basis; EU MiCA issuer/service eligibility verified.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Threat matrix includes confused deputy, revoked grant, cross-tenant access, stale consent/policy, wrong market, forged callback, unauthorized refund, credential leakage, poisoned retrieval, invalid model promotion, race synchronization and real SIP failures. Resolve three owned hardening obligations with executable proof; fresh security scans and external legal/provider evidence remain distinct.

Owned deferred obligations: NXS-HARDEN-CONCURRENCY-001, NXS-HARDEN-SUPPLY-001, NXS-HARDEN-SIP-001. Verify latest authority before execution.

## Exit

All 11 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
