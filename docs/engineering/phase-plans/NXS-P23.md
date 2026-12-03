# NXS-P23 — Metering and Cost

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P23.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read the [detailed pre-admission blueprint](../preparation/NXS-P23-implementation-blueprint.md) and [dependency-ordered work packages](../preparation/NXS-P23-work-packages.json) before implementation. These are proposed design, not start authorization. The work-package dependency order takes precedence over the thematic grouping below.

## Ordered implementation and acceptance

### Step 1: Durable usage and cost authority

Requirements: NXS-METER-001, NXS-COST-001.

Implement: Reuse P04 outbox and existing provider execution receipts; define immutable meter identity, currency/versioned unit prices and attribution; distinguish estimated versus settled usage; use PostgreSQL unique constraints and transactional outbox.

Acceptance: Replay, duplicate/out-of-order events, concurrent metering, rounding and reconciliation against source receipts.

Canonical requirements:
- NXS-METER-001: Durable usage metering
- NXS-COST-001: Deterministic/versioned cost attribution

### Step 2: Catalog, subscriptions and access

Requirements: NXS-COM-001, NXS-COM-002, NXS-COM-003, NXS-COM-004, NXS-COM-006, NXS-COM-007.

Implement: Version plans and subscriptions, entitlements and quota reservations; enforce at service boundaries, not UI; use P03/P05/P18 tenant and platform grants. Scoped partner delegation without new tenant authority.

Acceptance: Concurrent subscription changes, quota exhaustion, proration/grace/suspension, privilege isolation and no entitlement bypass.

Canonical requirements:
- NXS-COM-001: Versioned commercial catalog
- NXS-COM-002: Organization subscription lifecycle
- NXS-COM-003: Server-side entitlements and resource quotas
- NXS-COM-004: Usage budgets and overage controls
- NXS-COM-006: Scoped partner and White Label administration
- NXS-COM-007: Commercial control-plane API contracts

### Step 3: Markets and payment contracts

Requirements: NXS-COM-005, NXS-MKT-001, NXS-MKT-002, NXS-PAY-001, NXS-PAY-002, NXS-STABLE-001.

Implement: Model market eligibility, currency, fee catalog, ledger and reconciliation with immutable provider references; sandbox adapters only; exact invoice/settlement and idempotent webhook intake; default market/payment disabled, no custody.

Acceptance: Duplicate and forged callbacks, fees/rounding, out-of-order payment and refund exceptions, unsupported markets and rail rejection.

Canonical requirements:
- NXS-COM-005: Billing ledger and payment reconciliation
- NXS-MKT-001: Regional offers and currency-aware commercial policy
- NXS-MKT-002: Market enrollment and provider eligibility contracts
- NXS-PAY-001: Payment provider eligibility and cost catalog
- NXS-PAY-002: Membership fee recovery and payment adapter contract
- NXS-STABLE-001: Direct stablecoin settlement contracts

### Step 4: Self-service and subscriber support

Requirements: NXS-FLEET-001, NXS-OPS-001, NXS-OPS-002.

Implement: Reuse existing organization provisioner and Cell assignment after identity, eligibility, entitlement and reserved capacity; synthetic capacity until P28; build scoped support/feedback tickets and approved knowledge contracts, not tenant customer support.

Acceptance: Duplicate signup, waitlist, no charge without admission, ticket isolation, approved reply and escalation, audited financial exception.

Canonical requirements:
- NXS-FLEET-001: Self-service onboarding and capacity admission
- NXS-OPS-001: Platform customer support and feedback authority
- NXS-OPS-002: Governed support resolution and knowledge lifecycle

## Reference contracts

- [commercial-control-plane-roadmap](../commercial-control-plane-roadmap.md)
- [commercial-model](../../product/commercial-model.md)
- [payment-provider-strategy](../../product/payment-provider-strategy.md)
- [stablecoin-settlement](../../product/stablecoin-settlement.md)
- [international-market-strategy](../../product/international-market-strategy.md)
- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P23. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
