# ADR-0105: International market admission and regulatory authority

Status: proposed implementation contract; product owner authorized future scope on 2026-12-02. No market, provider, price or production deployment is activated by this ADR.

## Decision
Extend the commercial control plane with NXS-MKT-001 through NXS-MKT-012, allocated to P23–P32. Preserve P21 as the compliance authority; P27 implements the jurisdiction-specific extension rather than creating a second permission engine. P27 requires P26 because privacy and regional restore evidence are prerequisites. P30 must certify the international control plane before release. Individual countries can remain disabled indefinitely without blocking backend certification; external legal clearance is required for each real market.

The organization and recipient jurisdiction, channel, purpose, applicable sector and provider/data route determine authorization, not the billing country or a model inference. Version policy and approval evidence with effective periods and revocation. Deny unknown or conflicting eligibility or require qualified human resolution before new effects. Re-evaluate queued actions and retries at authoritative boundaries; record decisions without storing unnecessary personal data. Legal constraints cannot be overridden by a commercial subscription, partner role or provider fallback.

Country-specific rules, prices, taxes, contracts and live provider enablement are approved configuration, not baked-in assumptions. Keep cost attribution and quote/ledger identity deterministic. No automatic cross-cell relocation or unapproved international routing.

## Consequences
P23–P32 own the required implementation/proof; the future frontend exposes only backend-authorized capabilities. Legal, tax, data-protection and sector review, provider approval, measured costs, deployment and customer acceptance remain separate launch gates. See [international commercial strategy](../product/international-market-strategy.md).

P29 requires P27 READY/GO so fault certification of payment and stablecoin policy/treasury boundaries follows security hardening.
