# A08 — Master Owner architecture

Status: DESIGN_ONLY. One-owner operating model, not an implemented UI, API, grant or deployed service. Baseline PR92. Revalidate against the admitted P23–P30 implementation. Frontend work remains separately governed after backend certification.

## Authority and separation

One authenticated platform shell with commercial control, technical control, Owner AI and a unified exception inbox. This is a composition of authorized backend projections, not a root account, arbitrary SQL or universal tenant dashboard. Existing DashboardSchemaService is explicitly Organization-bound (NXS-DASH-001); do not turn it into a cross-tenant reader or invent an Organization for platform-global identity. Reuse tenant dashboard semantics for tenant surfaces only. Add platform-specific typed, permission-filtered contracts in their owning phases. Source references: domain/dashboard/service.py and registry.py, domain/auth/rbac.py and administration.py, api/auth_deps.py and authorization.py, cells/service.py and admission.py, audit/platform/producer.py, sentinel/service.py and policy.py. Existing domain authority remains authoritative.

Master Owner is a human operating role, not a permission wildcard. Separate platform observation, commercial control, support, infrastructure proposals, approval, execution and security/audit rights. Actual permission keys are defined and reviewed by owning phases; this design grants none. Partner and tenant contexts remain explicitly distinct. A platform principal cannot acquire tenant content merely by selecting a customer. Single human owner may authorize permitted decisions; cannot satisfy independent-review requirements by self-approval. Preserve separate service identities and independent emergency recovery.

## Shell and navigation

Persistent identity/context and release indicator; primary navigation: Overview, Business, Infrastructure, Operations, Intelligence, Security & Audit. Shared inbox with filters by severity, source, status and due date; authorized search of identifiers only. Tenant/partner views are separate sessions/scopes. Overview composes existing projections with source timestamps; never creates a second authoritative ledger or writes from widget data.

Business: organization onboarding/eligibility, versioned plans/subscriptions, entitlements and quotas, metering and cost, invoices/payment reconciliation, market/provider admission, partners, subscriber support and feedback.

Infrastructure: provider/account eligibility and quota, desired/observed nodes/workloads, shared services, logical Cells/placements, capacity and cost forecasts, provisioning plans/approvals, immutable releases, verification, backups/restore and incident status. A node is not a Cell or customer; adding a customer does not imply a new VM. No arbitrary shell, credentials, silent tenant moves or automatic paid conversion.

Operations: correlated exceptions, durable job lifecycle, retries/reconciliation, quarantine/escalation, runbooks, audit receipts and owner-unavailable safe mode. Intelligence: read-only evidence-grounded assistant, verified knowledge and candidate lessons, evaluation/model versions, resource budgets, action policies and kill switch. Manual deterministic control must remain usable when inference fails. Security & Audit: grants, session/revocation, policy revisions, bounded audit and review evidence, no raw secret access.

## Proposed read contracts

Typed projections, not final routes: scope and permission version; snapshot_id; source/release revision; observed_at/received_at; freshness deadline; data completeness; value or explicit unknown; evidence references; bounded pagination. Use authoritative source and consistent currency/period denominators. Distinguish collected cash, billed revenue, fees, costs, taxes, reserves and reconciliation. Never aggregate currencies without declared exchange-rate provenance. Unknown fee, health, capacity or cost is not zero. Display estimates separately from confirmed amounts. Avoid tenant content in platform metrics; bounded aggregates with drilldown only under explicit domain authorization. Every read/write and export checked server-side; UI hiding is not authorization.

No dashboard-wide database credential. Authorized projection reads can fail independently; partial data must identify which source is unavailable, not report all healthy. Cache key includes identity/scope/permission revision; invalidate on session revocation, context switch and policy changes. No stale writes or cross-scope cache. Limit pages, query fanout, notification rate and retention; redact secrets and customer content.

## Decisions and command boundary

Proposal -> validate preconditions -> present exact plan -> human approval or named certified policy -> typed executor -> reconcile -> verify -> receipt -> close or escalate. Each decision includes immutable plan hash, target scope/generation, source revisions, risk, cost and budget impact, expiry, expected effect, verification and rollback/compensation. Approval binds exact plan, current grant and authenticated actor; any change invalidates approval. Commands require idempotency identity and expected version, with durable accepted/rejected/ambiguous outcomes. A lost response requires lookup/reconciliation, not a new operation. Approval of proposal does not imply successful execution. High-impact financial, security, material infrastructure, destructive, model/release changes always owner-gated. Provider adapter credentials remain in dedicated authority. No self-authorizing model or generic execution console.

## Unified exception lifecycle

Stable incident key derived from registered source, scope and fault class; source version and occurrence identity; first/last seen, severity, evidence and responsible authority. State model proposed: OPEN, ACKNOWLEDGED, INVESTIGATING, DECISION_REQUIRED, EXECUTING, RECONCILING, VERIFIED_RESOLVED, QUARANTINED. Domain receipt determines effect; inbox state cannot override domain state. Reopen on new evidence or failed verification, preserve prior history. Group correlated repeated alerts without losing occurrences. Acknowledgement is not resolution; snooze cannot suppress critical policy. Distinguish hypothesis, confirmed cause, proposed action, observed effect and verified resolution. Missing evidence escalates. Notification links are not approvals; no secret-bearing push payload.

## One-owner operating routines

Daily deterministic brief: critical exceptions, onboarding waitlist, payment discrepancies, capacity/backup freshness, support SLA risks, pending approvals and unresolved issues. Weekly/monthly review: measured revenue/cash/cost reconciliation, retention, incident patterns, actual operator effort and capacity forecast; do not invent demand or profitability. Routine certified low-risk actions may execute under bounded policy, not repeated manual clicks. Owner absence: pause sensitive changes, retain eligible safe service, quarantine ambiguous effects, route critical escalation to independently configured contacts. No guaranteed 24/7 human SLA or zero-effort operation.

## End-to-end scenarios for later acceptance

1. Customer signup: verify identity/market/contract, check capacity and reservation before charge; reconcile payment, admit tenant through existing P05/P18 authority; show waitlist rather than charge without capacity. Duplicate request converges; tenant sees own status only.
2. Financial exception: receipt mismatch or ambiguous payment -> inbox -> scoped review -> verified reconciliation; never double charge or approve from notification/AI text. Ledger remains authoritative.
3. Shared database pressure versus Cell saturation: show measured distinct bottleneck, alternatives and actual quota/cost; owner reviews immutable plan; typed provisioner verifies target and budget, admits only after readiness. No automatic move of existing tenant or data service.
4. Failed node creation: ambiguous provider result -> reconcile original identity -> quarantine if unknown; no new creation or expense. Existing placement untouched.
5. Support/learning: ticket -> scoped evidence -> reproducible issue -> proposal -> verified fix or escalation -> versioned lesson/evaluation. Customer update reflects real receipt, not model confidence; no autonomous merge/deploy or training.
6. Model outage/poisoning: normal dashboard and inbox work; untrusted text cannot grant rights; stop switch prevents new model-led actions; reconcile in-flight effects. Knowledge revocation and rollback do not reactivate stale lessons.
7. Owner unavailable and restore: reject expired approval, independent recovery access, tested backup and restore, verify revocations and ledger before admission; no double send/charge.
8. Session/role change and frontend faults: deny stale and cross-context requests/exports, handle pagination, loading/partial/stale/empty/error, keyboard and responsive layout. Backend authority tests precede separate UI acceptance.

## Traceability and sequencing

Machine-readable module register A08-module-contracts.json links proposed surfaces to existing canonical requirements; mapping is many-to-many, not new requirements. P23 commercial contracts -> P24 read projections/inbox -> P25 typed recovery/action lifecycle -> P26 continuity -> P27 security -> P28 capacity/operator effort -> P29 fault tests -> P30 backend acceptance -> P31 immutable package -> P32 separately authorized activation. Actual UI components, final route names, interaction design and frontend tests belong to separately approved frontend plan. No live market/provider/model activation or new role by this document.

## A08 exit

Documentation-only validation: module references and canonical requirement ownership, explicit read versus write boundary, eight scenario contracts, no omission of existing product surfaces, no code/state change. Future implementation must prove authorization, concurrency, idempotency, isolation, freshness, truthful status, safe recovery and measured owner workload. A12 reconciles this delta; no phase READY/GO inferred.
