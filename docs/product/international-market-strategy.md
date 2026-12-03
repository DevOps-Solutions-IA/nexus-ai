# International SaaS strategy and market admission

Planning approved for future development on 2026-12-02. Prices are hypotheses for customer research, not binding offers, measured willingness to pay or enabled runtime configuration. No market has legal clearance or production availability.

## Product families
One governed backend and catalog, not separate software forks: Nexus Voice (voice/telephony); Nexus Engage (messaging and customer engagement); Nexus Automation (workflows/tools); Nexus Enterprise (multi-team operations and control); Nexus Partner (delegated distribution/White Label). Names and final trademark/brand review remain provisional. Map offerings to the existing capability catalog and certified limits.

## Pricing hypotheses
USD/month, excluding consumption, taxes and implementation. Validate price floors against actual provider costs, infrastructure, support, acquisition and risk reserve; obtain owner approval before publication.

| Market group | Starter | Business | Enterprise from |
|---|---:|---:|---:|
| Latin America | 199 | 599 | 1999 |
| Spain | 299 | 799 | 2499 |
| United States | 399 | 999 | 2999 |
| United Arab Emirates | 499 | 1499 | 4999 |

Initial White Label hypothesis: USD 3999+/month plus negotiated consumption. Starter example: 3 agents, 5 users, 10 workflows, one WhatsApp channel and one line; Business example: 15 agents, 25 users, 50 workflows, five WhatsApp channels and five lines. Enterprise and Partner quotas are negotiated within proven capacity. Indicative one-time onboarding from USD 500/1500/5000/10000 for Starter/Business/Enterprise/White Label respectively. Do not promise these limits or fees until supported by pilot and P28 evidence. Regional pricing is not regulatory permission. Currency conversion, invoice jurisdiction and tax treatment require approved versions; no automatic tax exemption. Provider costs and customer prices remain separate. Example USD 0.10 cost / 0.20 sale per voice minute is scenario analysis only, not a benchmark. Never configure unlimited usage as an unrestricted budget.

## Candidate markets
All disabled by default. Priorities are hypotheses, not a finding of market demand.

| Market | Proposed entry | Initial use cases | Legal research starting point |
|---|---|---|---|
| CO | Pilot first | Automotive, hospitality, BPO | Ley 1581/2012, Ley 2300/2023, DIAN tax/export requirements |
| MX | First expansion | Services, BPO, integrators | LFPDPPP decree 20 March 2025 and subsequent applicable instruments |
| CL | Second expansion | Services and technology | Ley 19628 as amended by Ley 21719 (BCN identifies 1 Dec 2026 effective date; verify current consolidated text) |
| PE | Second expansion | Commerce and service automation | Ley 29733 and DS 016-2024-JUS |
| ES | European expansion | Services, property and B2B | GDPR, AI Act, Spanish privacy/e-communications and sector rules |
| US | Advanced expansion | Inbound support, authorized contacts | TCPA/FCC AI voice ruling, federal/state privacy, recording and sector rules |
| AE | Premium expansion | Hospitality, property and enterprises | Federal PDPL, telemarketing resolution 56/2024, applicable free-zone/sector rules |

Legal research starting points recorded 2026-12-02 (not independently verified in full); legal counsel must verify the current text, application, exceptions, territorial reach and subsequent changes before approval. These are sources for research, not executable policy or a comprehensive legal opinion.

- CO: https://www1.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=49981 ; https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=213990 ; https://normograma.dian.gov.co/dian/compilacion/docs/oficio_dian_15981_2026.htm
- MX: https://dof.gob.mx/index_111.php?day=20&month=03&year=2025
- CL: https://www.bcn.cl/balance-legislativo/detalle/ficha_LEY_21719_2024-12-13
- PE: https://www.gob.pe/institucion/anpd/normas-legales/6554453-16-2024-jus
- ES/EU: https://eur-lex.europa.eu/eli/reg/2016/679/oj/spa ; https://eur-lex.europa.eu/eli/reg/2024/1689
- US: https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf (FCC 24-17, verify scope and later rules)
- AE: https://u.ae/en/about-the-uae/digital-uae/data/data-protection-laws ; https://u.ae/en/information-and-services/infrastructure/telecommunications

## Market activation checklist
Qualified review of contracting entity, licenses, taxation and invoicing, customer/controller/processor roles, DPA/subprocessors, data routing and transfers, sector constraints, consent and revocation, suppression lists, recipient time zone/communication windows, AI disclosure, recording, retention/deletion/rights, incident notification, provider terms and channel eligibility. Approve actual offer, price, capacity, SLA and support; run synthetic tests and pilot acceptance. Record reviewer, evidence, validity period, scope, approved policy revision, immutable release and explicit owner decision. No real outbound communication, customer data or charges from an unapproved market. A change in law, provider, route or policy triggers review and safe suspension where needed. Do not assert that one country-level setting suffices for multiple applicable jurisdictions.

## Company and provider operating model
DevOps Solutions IA / Nexus AI business unit is proposed subject to legal entity and IP/contract review. Define accountable functions for Product, Engineering/SRE, Commercial, Customer Success, Trust & Compliance and Finance; no staffing commitments implied. Start with Colombia as a contracting-base hypothesis; assess local entity, accounting, tax/export and payment eligibility with advisers before sales. Provider-neutral AI APIs; ElevenLabs voice boundary; Asterisk/Kamailio plus approved SIP; official Meta channel integration; regional SMS/email and authorized payment adapters. No provider, paid service or geographic data residency is automatically enabled. PostgreSQL, Valkey and NATS remain established logical infrastructure components. Validate provider cost/availability, supported markets, data protection terms and portability before selection.

## Phase ownership and evidence
| Phase | Mandatory new scope | Proof |
|---|---|---|
| P23 | MKT-001/002: regional offers, eligibility and approval contracts | Versioned quote and eligibility; default deny, no activation |
| P24 | MKT-003: market economics and service objectives | Reconciled metrics and denominators |
| P25 | MKT-004: policy continuity | Recovery without new unauthorized external effect |
| P26 | MKT-005: jurisdiction-aware restore | Verified retention, transfer and recovery boundaries |
| P27 | MKT-006/007: jurisdiction enforcement and privacy | Provenance, negative tests, provider/sector and rights review |
| P28 | MKT-008: market/offer capacity | Measured workload and cost envelopes |
| P29 | MKT-009: fault and policy continuity | No unauthorized contact/routing or duplicate charge |
| P30 | MKT-010: exact backend certification | All technical requirements validated |
| P31 | MKT-011: onboarding/release | Immutable contracts, configuration and runbooks |
| P32 | MKT-012: controlled market admission | Explicit authorization and independent legal/operational evidence per market |

Frontend follows backend certification: localized website/offer and onboarding, Master Owner market approval and policy/price management, Organization Owner approved channels/consent/budget, Partner scoped portfolio, operator disclosure/escalation, developer policy-aware contracts. No frontend phase added to backend registry. See ADR-0105 and canonical NXS requirements.

Payment procurement and fee recovery are governed by [payment provider strategy](payment-provider-strategy.md) and NXS-PAY-001..011. No processor is approved or integrated.
