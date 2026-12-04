# NXS-P27 — Security Hardening

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P27.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P27-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Core hardening and supply-chain

Requirements: NXS-SEC-002, NXS-SEC-004, NXS-SUPPLY-001.

Implement: Separate identities, scoped credential broker, secure ingress, nonroot and role grants; resolve open concurrency, supply-chain and SIP obligations with actual cause evidence. Fresh resolved dependency/image scans; review secret and artifact custody.

Acceptance: Threat model, RBAC/RLS negatives, credential isolation/rotation, race tests with observable barriers, SIP reproduction/fix, SAST/SCA/image scans; critical/high block.

Canonical requirements:
- NXS-SEC-002: Credential broker isolation
- NXS-SEC-004: Production security hardening
- NXS-SUPPLY-001: Software supply-chain integrity

### Step 2: Commercial and jurisdiction safety

Requirements: NXS-COM-011, NXS-MKT-006, NXS-MKT-007, NXS-PAY-006, NXS-STABLE-002.

Implement: Enforce versioned market and privacy policy, provider eligibility, fraud-resistant ledger and approval, lawful stablecoin settlement and no custody/private keys. Unknown approval blocks activation.

Acceptance: Cross-tenant/partner access, forged callback, refunds/discount privilege, retention and privacy, unapproved market/provider denial.

Canonical requirements:
- NXS-COM-011: Commercial authority and fraud-resistance certification
- NXS-MKT-006: Versioned jurisdiction policy enforcement
- NXS-MKT-007: Privacy operations and provider due diligence
- NXS-PAY-006: Acquirer and payment compliance approval
- NXS-STABLE-002: Stablecoin treasury and jurisdiction eligibility

### Step 3: Fleet, assistant and learning authority

Requirements: NXS-FLEET-006, NXS-OPS-008, NXS-LEARN-004.

Implement: Typed least-privilege execution, step-up approval, plan hash/expiry, budget and target bounds; separate model and executor. Validate untrusted tickets/logs and dataset provenance; no self-granted privileges or unauthorized production model promotion.

Acceptance: Prompt injection, poisoned data, stale approvals, unauthorized tool/model promotion, secret extraction and scope violation; kill switch and independent review.

Canonical requirements:
- NXS-FLEET-006: Infrastructure execution and owner approval boundary
- NXS-OPS-008: AI operations trust boundary and progressive autonomy
- NXS-LEARN-004: Learning privacy and model promotion authority

## Reference contracts

- [tenancy](../tenancy.md)
- [standards](../standards.md)
- [international-market-strategy](../../product/international-market-strategy.md)
- [payment-provider-strategy](../../product/payment-provider-strategy.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P27. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
