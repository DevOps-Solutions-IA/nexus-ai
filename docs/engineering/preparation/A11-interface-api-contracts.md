# A11 — Versioned API and interface preparation

DESIGN_ONLY. Baseline 93fae47fb61ed1bfa79d086b4a62c2b593d82e9d. No frontend, route, grant, runtime or official phase change. ADR-0007 backend-before-frontend remains binding. A11-existing-api-inventory.json describes literal source decorators, not deployed OpenAPI. Regenerate actual OpenAPI from the accepted backend before frontend implementation. Never infer permission from an HTTP method, route name or menu visibility. Service-layer checks remain mandatory.

## Product surfaces and authority

Public website: approved brand, market-specific eligibility, truthful availability, security/trust, demo/contact and legal content. No live checkout or customer launch merely because a design exists.

Master Owner: A08 commercial/technical/AI/security and exception inbox. Distinct platform observation, support, financial, infrastructure, security and approval rights. No universal tenant-content reader. Business workflow reserves capacity before charge and verifies settlement before admission. Fleet workflow previews immutable plan and quote, approves exact plan hash, dispatches via typed authority, reconciles and verifies before admission. Owner AI offers evidence-grounded proposals; a model cannot grant permissions, access secrets or directly execute side effects.

Organization Owner: existing current-organization API, dashboard, customers/conversations, agents/tools, integrations, channels, workflows, campaigns/schedules, operator handoffs, permissions, own entitlements/usage/billing/audit. Platform organization creation is not public signup. No cross-tenant read through an organization ID or browser-selected context. P23 owns commercial admission.

Operator workspace: assigned conversations and task queues, minimum permitted customer context, voice/messaging and human handoff. Display real receipt and terminal status, not an optimistic success.

Partner/White Label: explicit delegated portfolio, approved offers, branding, scoped onboarding, commission and billing views; no transitive platform grants or cross-portfolio exports.

Developer experience: versioned documented OpenAPI, sandbox examples, bounded credential management and verified webhooks. Never expose provider secrets, internal resolver or private database APIs to browsers.

## Shared API rules

Preserve existing /api/v1 routes and legacy compatibility. New operations require reviewed OpenAPI schemas, stable operation identifiers, authorization, error contracts, backward-compatibility and deprecation policy. Use bounded bodies, registered filters/sorts and opaque cursor/snapshot pagination. Existing audit high-water semantics remain unchanged. Export scope must not exceed read scope. All money is exact with currency and scale; estimated amounts, missing observations and confirmed values differ. UTC timestamps plus user-selected presentation timezone. Platform aggregates use authorized projections, never a new universal database reader.

Future read projections include source/version, observed_at, freshness, completeness and scope. Distinguish loading, empty, partial, stale, unknown, unavailable, permission-denied, expired-session, validation, conflict, rate-limited, accepted/pending, ambiguous and verified terminal. Preserve safe problem-details codes and correlation identifiers; never rewrite all 403 responses to 401. No unauthorized object existence, stack traces or raw secrets. HTTP 2xx is not proof of an external effect.

Mutations bind idempotency identity, target, expected revision and authenticated actor where required. A lost response is reconciled by original operation identity; no blind retry or new identity. A conflict refreshes authoritative state without silently overwriting it. Sensitive previews show plan hash, scope, cost, approval expiry, impact, verification and compensation. Authorization, approval, dispatch and verified completion are distinct. Optimistic UI cannot mark a charge, node, grant or other irreversible effect complete.

## Session boundary

Existing auth login/refresh return access and refresh credentials to the session client. Future browser integration proposes a reviewed server-side session/BFF using secure HttpOnly cookies, CSRF/origin protection and controlled token rotation. This is not current backend behavior. No localStorage token persistence or logging. Serialize session refresh; do not replay ambiguous mutations after refresh. Scope switching clears prior content, aborts pending reads and prevents late responses from repopulating the wrong cache. Cache keys include authenticated principal/scope/permission revision; no shared private cache across users. Revocation/logout invalidate access. Preserve legitimate simultaneous sessions within the backend contract.

## UX and accessibility

Enterprise neutral design with purposeful status colors and readable typography. Responsive desktop/tablet/mobile; no clipped text or inaccessible controls. Visible scope, stable navigation, keyboard/focus order, screen-reader labels, reduced motion, text zoom and accessible error feedback. Target WCAG 2.2 AA at implementation. Color is never sole status signal. Tables use bounded pagination and accessible horizontal overflow or summary/detail at small widths. Explicit demo/empty/stale states; no invented financial or uptime metrics. Confirmation for destructive or high-impact changes must identify exact effect and target.

## Acceptance and phase boundary

P23-P29 own commercial/operational/security/native-capacity/fault contracts. P30 certifies backend; P31 packages immutable OpenAPI and release evidence; P32 separately authorizes activation. Separate frontend roadmap and owner approval are required after backend acceptance. No future frontend implementation is authorized by this design. A11-acceptance-cases.json defines proposed scenarios (NOT_RUN), not executed UI tests. Verify real API/role/entitlement parity, browser cache/session isolation, concurrency, sandbox payment/handoff, accessibility, responsive visual checks, security, failure states and independent release review. A12 must preserve these documents and all prior work.
