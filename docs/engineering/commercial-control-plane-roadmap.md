# NEXUS commercial control plane — future implementation roadmap

**Status:** planned requirements, not implemented. Product scope approved 2026-12-02; detailed architecture and phase acceptance must be reviewed at admission. No phase closure or deployment authorization follows from this document.

## Phase allocation and exit evidence

| Phase | Required commercial scope | Required evidence at phase exit |
|---|---|---|
| P22 | Existing audit authority prerequisite; no new commercial implementation | Existing P22 certification only |
| P23 | METER-001, COST-001, COM-001..007: authoritative usage, provider costs, plan catalog, subscriptions, entitlements, quotas, budgets, billing/payment reconciliation, partners, backend APIs | Immutable revision history, deterministic arithmetic, concurrency and idempotency tests, tenant/partner authority and contract tests, sandbox billing lifecycle |
| P24 | COM-008: operational and commercial telemetry | Privacy-safe metrics, alert/SLO and reconciliation-lag tests |
| P25 | COM-009: interrupted operations and ambiguous provider outcomes | Crash/retry/fencing/reconciliation evidence, no duplicated financial effects |
| P26 | COM-010: commercial backup and restore | Encrypted restore, ledger consistency, RPO/RTO measurements |
| P27 | COM-011: security and fraud-resistance | Cross-tenant and delegated partner negatives, signed/replayed callbacks, privilege and price tamper tests |
| P28 | COM-012: capacity | Measured limits, fair admission, concurrent reservation/ledger correctness |
| P29 | COM-013: chaos and recovery | Controlled duplicate/out-of-order event and outage tests, no double billing, measured restoration |
| P30 | COM-014: commercial backend certification | Exact candidate, all commercial requirements validated and complete prior-phase evidence |
| P31 | COM-015: release | Immutable API/migration contracts, artifact identity, operator and rollback guides |
| P32 | COM-016: deployment | Authorized synthetic end-to-end commercial smoke, reconciliation, rollback readiness |

Requirement IDs in this table carry the canonical NXS- prefix. The registry is authoritative; this document does not replace the phase gate.

## P23 implementation order

1. Register authoritative subsystem usage receipts with durable identity, tenant, unit, period, provenance and confirmed/estimated/reconciled state. Model tokens, voice/telephony duration and messaging by provider-specific units; do not bill guessed units.
2. Version provider cost/rate definitions separately from customer price definitions, with deterministic decimal arithmetic, effective periods, currency and rounding policy.
3. Publish configurable plans and price revisions: capabilities, resource quotas, included usage, add-ons, discounts and contract overrides. Starter, Business, Enterprise and White Label are illustrative names; no fixed prices or limits. Preserve prior subscriptions/invoices on edits.
4. Implement subscription lifecycle, effective dates, renewals, upgrades/downgrades, scheduled transitions, proration, grace, suspension and reactivation. Never delete tenant data on downgrade; limit new operations and provide a controlled transition.
5. Enforce entitlements at service/API/worker boundaries before resource creation or consumption. Count agents, users, workflows, channels, lines and integrations; concurrency-safe reservations; authorization remains independent of commercial status. All plans receive mandatory security.
6. Implement included usage, budget limits, threshold alerts (configurable 80/90/100 percent), overage, top-up, reservation/settlement and reconciliation policies. Define safe behavior for in-flight work, unavailable authorities and ambiguous provider outcomes.
7. Implement immutable invoice and payment ledger, recurring subscriptions, usage charges, discounts, credits, adjustments, authenticated and idempotent payment events, manual reconciliation and sandbox adapter. Distinguish actual provider expense, billed revenue, collected cash and gross margin. Live processor, statutory invoices, tax and foreign exchange policy must be separately approved before real charging.
8. Implement scoped partner/White Label delegation and branding with explicit tenant assignment, revocation, negotiated contracts and partner margins; no implicit cross-tenant or cross-cell access.
9. Publish versioned control-plane API contracts and audit events for all three intended panels. Validate security, tenant isolation, concurrency, price history, quota bypass and payment replay. No UI work during P23.

## Future frontend handoff (after backend certification)

- Master Owner: organization onboarding, plans/prices, subscriptions, discounts, quotas, usage, costs, invoices/payments, revenue/margins, partners, controlled activation/suspension, audit and operational status. Platform rights are explicit and audited, not unlimited access to tenant content.
- Organization Owner: own organization, agents/users/workflows/channels, integrations, subscription, consumption/budget, invoices/payments and permitted plan changes; no cross-tenant data.
- Partner / White Label: delegated organization portfolio, brand settings, authorized subscriptions and pricing, partner commissions/margins and scoped audits; revocation and tenant isolation always apply.
- These are separate role-specific surfaces; frontend must not implement business authority, pricing or quota logic. Future frontend plan requires accessibility, responsive design, secure sessions, RBAC and entitlement negative tests, contract compatibility, and end-to-end acceptance per role. No frontend phase has been activated or added to the 33-phase backend registry.

International commercial extension NXS-MKT-001..012 is mandatory future scope, allocated by phase in [international strategy](../product/international-market-strategy.md) and [ADR-0105](../adr/0105-international-market-admission.md). P27 depends on P26 for privacy/restore evidence. All countries remain disabled until individually approved.

Payment procurement, transparent fee recovery, provider compliance and approval are mandatory future scope NXS-PAY-001..011; see [payment provider strategy](../product/payment-provider-strategy.md). No gateway integration is authorized by this planning change.

Optional direct stablecoin receipt for own SaaS invoices is mandatory future backend scope NXS-STABLE-001..005 (all live rails disabled); see [stablecoin strategy](../product/stablecoin-settlement.md).

NXS-FLEET-001..012 adds mandatory future single-owner operations and fleet growth contracts, P23–P32. See [single-owner fleet operations](../product/solo-owner-fleet-operations.md); no live provisioning or expansion of existing Sentinel authority.

NXS-OPS-001..013 and NXS-LEARN-001..009 add mandatory future owner AI, subscriber support, verified learning and optional controlled model adaptation scope across P23-P32. See [Owner AI and continuous learning](../product/owner-ai-and-continuous-learning.md). No live model training or expanded Sentinel authority.

NXS-INFER-001..006 adds mandatory CPU-only free-first Owner AI inference scope across P24/P28-P32, including a measured candidate selection and admission gate. See [free-first inference](../product/free-first-owner-ai-inference.md).

## Non-negotiable lifecycle

One writer per worktree; no destructive history changes. Start only on registered branch with controlled lock and passing preflight, close with local and exact GitHub gates, independent review, evidence and formal READY/GO. No merge or production deployment without explicit authorization. Keep this roadmap synchronized with canonical requirements; no new requirement may be silently deferred or marked validated. No real customer data, secrets or live financial transactions in certification.
