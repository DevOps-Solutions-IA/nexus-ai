# ADR-0104: Commercial control-plane roadmap

Status: Proposed implementation contract; roadmap scope authorized by product owner on 2026-12-02. Formal phase admission and design review remain required. No commercial subsystem is implemented by this record.

## Context
NEXUS must support configurable commercial plans, subscriptions and usage-based charging without compromising its backend-first design, organization isolation, cell placement or audit authority. P23 already owns metering and deterministic cost attribution. The product requires a commercial control plane before backend certification.

## Decision
Extend P23 with NXS-COM-001 through NXS-COM-007. P23 depends on P22 READY/GO; P24 depends on P23 READY/GO. P24-P32 own subsequent observability, recovery, security, capacity and release proofs (NXS-COM-008 through NXS-COM-016). Do not alter closed phase records or claim a new phase is approved. The canonical requirements registry is the mandatory scope authority.

PostgreSQL is authoritative for tenant commercial data, reservations and immutable ledger facts. Forced RLS, separate platform and tenant authority, least privilege and existing audit/outbox contracts apply. Plan revisions and provider rate revisions are immutable when effective; entitlement checks do not replace RBAC. No language model may assign prices, privileges or financial authority. Provider cost and customer revenue are distinct; never fabricate missing usage. Ambiguous external operations require reconciliation rather than blind retries.

Three future UI roles consume bounded versioned backend APIs: Master Owner (explicitly authorized platform commercial administrator, not unrestricted tenant access), Organization Owner (own tenant), and Partner/White Label (only explicitly delegated organizations). Branding is metadata, not an isolation boundary. No automatic cross-cell reassignment or tenant hierarchy is assumed.

## Consequences and scope boundaries
- P23 implements the backend, not the UI. The implementation design and acceptance matrix must precede coding.
- No fixed commercial prices, real provider selection, paid infrastructure, live charges, taxation or statutory invoicing is authorized by this ADR. Use sandbox/payment-neutral contracts and explicit manual reconciliation; authorize and certify any live provider and applicable regulatory configuration separately.
- P30 cannot certify without the commercial requirements validated; P31/P32 retain existing release and deployment authorization gates.
- Frontend work is separately planned after backend certification (ADR-0007); its role-specific panel acceptance and exact delivery schedule require a separate governed frontend plan.
- Existing historical evidence and P22 candidate remain unchanged. See [commercial roadmap](../engineering/commercial-control-plane-roadmap.md).
