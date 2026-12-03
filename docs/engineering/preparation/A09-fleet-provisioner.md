# A09 — Governed infrastructure provisioner

DESIGN_ONLY. No provider selected, account created, credential acquired, infrastructure purchased, live provisioning or phase admission. Baseline PR93. The future provisioner owns NEXUS infrastructure; the existing OrganizationProvisioner owns tenant creation. Never substitute one for the other. Revalidate against actual predecessor closure.

## Authority and topology

Persist provider account, region, node identity, workload identity, release digest, logical Cell and Organization placement as separate entities. Node and workload bindings are versioned; provider resource identifiers are unique within provider/account/region. Desired state and observed state are independent; observed records have source, timestamp, generation and freshness. Shared PostgreSQL, cache, NATS and edge service capacity are separate from Cell capacity. A new node is not automatically an admitted Cell. Existing CellPlacementService and PlacementAdmission retain placement authority; no automatic reassignment. OrganizationProvisioner retains P05 authority. Sentinel supplies evidence and proposals, not provider credentials or arbitrary execution.

## Proposed typed plan and lifecycle

Immutable plan revision includes operation identity, action kind, target role and expected generation, approved account and region, architecture, resource envelope, network policy, immutable release/template digests, secret references only, dependency readiness, quota/price evidence, currency and cost horizon, budget impact, expiry, verification checklist, compensation conditions and audit correlation. Canonical serialization and hash version must be fixed at implementation. A changed field invalidates the approval. Distinguish proposal, permission, approval, execution, observation and admission.

Durable PostgreSQL job state machine: PLAN -> RESERVE -> APPROVAL -> APPLY -> RECONCILE -> VERIFY -> ADMIT. Before any provider side effect recheck grant, policy revision, approval hash/expiry, resource reservation, target generation, quote freshness and stop flag. Persist operation intent and stable idempotency key before dispatch. Keep external request identifiers and normalized receipts. Use DB-clock lease and monotonic fencing; stale worker cannot write or admit. Never hold database locks over provider calls. Outbox records state changes atomically; consumers deduplicate. The provider's supported idempotency/reconciliation semantics must be proved individually. Unknown outcome remains RECONCILE or QUARANTINE, not a new create/delete. Retry only known-safe operations with the original identity and bounded attempts/cooldown. Compensation is a distinct typed approved operation, with evidence that no authoritative data or existing placement will be destroyed. Cancellation before dispatch releases reservation; cancellation after dispatch requires reconciliation. Reservations associated with ambiguous effects remain counted until resolved.

## Adapter boundary

Provider adapter exposes bounded discover, quota, quote, submit, observe and reconcile operations, plus explicitly approved compensation. No general shell, arbitrary URL, unrestricted cloud API or arbitrary user-supplied bootstrap command. Dedicated executor identity and short-lived scoped credentials from a broker; never expose credentials to browser, model, Sentinel, audit payloads or logs. Adapter registration declares supported account/region/architecture/action, idempotency, failure classification, quote validity and evidence. Mock adapters only in P25; P27 enforces authorization; P32 requires actual provider eligibility and explicit activation. Bootstrap images and declarative templates must be reviewed and pinned. Initial bootstrap and emergency access independent of the dashboard.

## Capacity and cost control

Measure each bottleneck and certified envelope before proposing growth. Available capacity equals admitted envelope minus observed demand, outstanding reservations and safety headroom; multi-resource constraints must all pass. Thirty standard organizations is a target, not a guarantee. New signup uses P23 durable admission checks, verified owner, approved market/contract, capacity reservation and settled payment before activation. If capacity is unavailable, waitlist before charge. Shared data service pressure produces a shared-service proposal, not automatic Cell creation or database sharding. Worker additions preserve placement and fencing. New Cell registration and admission use existing authority only after readiness. Unknown/stale measurements deny new admissions where safety requires, rather than invent zero usage.

Free-only default: confirm real account-wide quota, provider terms, expiry/reclaim rules, regional availability, recurring and one-time compute/storage/network/egress/backup/tax costs. Missing price or eligibility blocks plan. Use exact money representation, explicit currency, period and quote source; do not add unlike currencies. Compare actual forecast, existing commitments, pending reservations and headroom under versioned budget. Concurrent reservations serialize at account/budget authority; no oversubscription. No automatic paid fallback or new accounts to bypass quotas. Paid or material production changes require owner step-up approval even if an assistant proposes them. Future automatic no-cost low-risk actions require individually certified policy, allowed targets, explicit caps, rate/concurrency limits, cooldown, expiry and kill switch. Free compute does not establish zero total operating cost.

## Verification and admission

Verify provider resource identity against the original plan; bootstrapped workload attestation/release digest, architecture, network isolation, least privilege, service dependencies, migration compatibility, backup/recovery, health/readiness and measured capacity. Record each independent observation with freshness and verifier authority. Health alone is not admission. Any mismatch, partial bootstrap, security failure, expired policy or missing evidence quarantines the resource and prevents new traffic. Do not retire or replace authoritative data services automatically. Approved retirement requires drained work, protected data, dependency checks, existing placement protection and separately governed compensation. Restore requires isolated rehearsal and explicit authorization.

## Failure and acceptance scenarios

- Concurrent same-identity requests converge; different requests racing a quota cannot exceed budget/reservation caps.
- Crash before intent commit causes no effect; crash after dispatch reconciles same identity without duplicate node or charge.
- Stale lease, target generation, approval, quote, provider eligibility or stop flag denies further effects.
- Provider timeout, rate limit, unexpected price or unknown create/delete result leaves durable evidence and safe quarantine; no blind retries.
- Partial bootstrap, wrong architecture/digest, network isolation failure or missing backup denies admission.
- Shared PostgreSQL pressure and Cell worker pressure produce distinct evidence-based alternatives; no silent tenant relocation.
- Quota exhaustion, cost unknown and owner offline preserve eligible existing service and pause unsafe new admissions.
- Model unavailability does not prevent deterministic approval/inventory/reconciliation; model text cannot authorize provider actions.
- Duplicate signup or settlement receipt cannot create duplicate Organization or placement; no charge for known unavailable service.
- Recovery verifies encrypted off-host state, revocations, payment and provider receipts; no replay of ambiguous external effects.
- Native ARM64/AMD64 workload measurement, saturation and recovery are separate from QEMU functional tests.
- Release rollback preserves ledger, placement, configuration and evidence; no automatic destructive cleanup.

## Phase contract

P23 FLEET-001 tenant admission contracts and synthetic capacity; P24 FLEET-002/003 inventory and owner projections; P25 FLEET-004 durable jobs with mock adapters; P26 FLEET-005 independent recovery; P27 FLEET-006 executor and approval boundary; P28 FLEET-007/008 native capacity and budget; P29 FLEET-009 fault certification; P30 FLEET-010 exact backend acceptance and measured owner workload; P31 FLEET-011 immutable plans/templates/runbooks; P32 FLEET-012 approved live bootstrap and growth. Actual API names, physical schema, provider choice, resource limits and tooling are deferred to their owning phases. All mandatory gates remain intact. This document is not proof of production functionality.
