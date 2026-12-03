# NXS-P24 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Observation is not authority. Produce a read-only platform projection with event identity, source generation, observed_at, received_at, validity window, provenance and completeness. Keep metrics bounded; tenant IDs belong in authorized correlated records, not high-cardinality metric labels. Derive rates from durable receipts and reconcile totals with P23 ledger; missing values stay unknown. Owner exception inbox uses stable incident keys, versioned transitions, acknowledgement and escalation; never resolve from model text alone. Separate desired from observed fleet inventory with provider/account/node/workload/Cell/placement IDs. Approved knowledge revisions carry source digest, release compatibility, classification, reviewer, expiry and revocation. Local inference uses a replaceable authenticated adapter with typed proposals, bounded context, no credentials or write access; deterministic reports still work when inference is off.

## Existing authority inventory

- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)
- [src/nexus_ai/core/config.py](../../../src/nexus_ai/core/config.py)
- [src/nexus_ai/infrastructure/event_outbox.py](../../../src/nexus_ai/infrastructure/event_outbox.py)
- [src/nexus_ai/events/registry.py](../../../src/nexus_ai/events/registry.py)
- [src/nexus_ai/cells/service.py](../../../src/nexus_ai/cells/service.py)
- [src/nexus_ai/domain/dashboard/service.py](../../../src/nexus_ai/domain/dashboard/service.py)
- [src/nexus_ai/audit/platform/worker.py](../../../src/nexus_ai/audit/platform/worker.py)
- [src/nexus_ai/agents/models/registry.py](../../../src/nexus_ai/agents/models/registry.py)
- [src/nexus_ai/sentinel/service.py](../../../src/nexus_ai/sentinel/service.py)

## Dependency-ordered implementation packages

### 1. NXS-OBS-002 — End-to-end observability

Dependencies: NXS-SCALE-001.

Metrics, traces, logs, SLOs and correlation span cells, channels and tenant operations.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-COM-008 — Commercial telemetry and reconciliation alerts

Dependencies: NXS-COM-007, NXS-OBS-002.

Monitor receipt lag, duplicate/conflicting events, quota reservations, budget thresholds, billing reconciliation, cost and revenue aggregates, subscription lifecycle and payment adapter health. Bounded cardinality, privacy-safe traces, defined SLOs and alert routing; no customer payloads or secrets in telemetry.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-FLEET-002 — Global fleet inventory and resource identity

Dependencies: NXS-FLEET-001, NXS-OBS-002, NXS-SRE-001.

Distinguish provider account, environment, region, physical/virtual node, workload, shared control/data-plane service, logical Cell and tenant placement. Maintain versioned desired/observed inventory, immutable identities, topology, dependencies, architecture, release digest, health, quota and provider-cost provenance. A node may serve multiple bounded workloads; a Cell is not a VM and a tenant is not a node. Inventory discovery does not grant execution authority.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-MKT-003 — Market economics and service-level evidence

Dependencies: NXS-MKT-001, NXS-COM-008.

Measure per-market provider and service cost, revenue, gross margin, retention, acquisition/onboarding/support costs and approved pilot outcome metrics with documented denominators, currency and reconciliation. Instrument channel and workload SLOs; do not infer market demand or publish unverified savings or uptime.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-PAY-003 — Payment net yield and reconciliation metrics

Dependencies: NXS-PAY-002, NXS-MKT-003.

Measure settled net proceeds, actual fee and FX variance, payment success, churn, disputes, refunds, payout lag, reserve liquidity and effective collection cost by provider and market. Distinguish fees, recoverable input tax, tax withheld, cash and revenue; report with bounded and privacy-safe metrics. Include stablecoin network, RPC/screening, treasury and off-ramp costs, depeg/FX and settlement variance separately.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-FLEET-003 — Solo-owner exception center and service operations

Dependencies: NXS-FLEET-002, NXS-COM-008, NXS-PAY-003.

Provide bounded Master Owner operational summaries, customer onboarding/support queues, service/Cell/node health, actual usage/cost, cash/reconciliation exceptions, backup freshness, release state and correlated incident inbox with deduplication, severity, escalation and acknowledgment. Separate platform metrics from tenant content; no invented telemetry. Routine tasks automated where certified, decision-required queue for owner; notifications and read-only reporting remain useful without AI provider.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-OPS-003 — Master Owner AI assistant and unified decision inbox

Dependencies: NXS-OPS-002, NXS-FLEET-003, NXS-SRE-001.

Design a platform-scoped owner assistant with a separate live principal and least-privilege read APIs for commercial summaries, verified metrics, sanitized incidents, feedback, support and fleet proposals. Ground findings in versioned references, timestamps and actual evidence; distinguish hypothesis, confirmed fact and executed action. Present consolidated daily/weekly brief, prioritized exceptions and explicit decision queue. Reuse Sentinel for SRE and existing domain authorities for actions; never grant the model a generic root, tenant identity, credentials or direct external side effects. Model outage leaves normal dashboard, alerts and manual control functional.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-OPS-004 — Feedback-to-product improvement analytics

Dependencies: NXS-OPS-001, NXS-FLEET-003.

Classify and deduplicate authorized feedback, identify recurring issue patterns, impacted releases, frequency, severity and customer impact with privacy-safe aggregates and evidence references. Create structured investigation or enhancement proposals; maintain traceability from feedback to reproducible issue, approved change, release, verified resolution and customer communication. No inferred demand or fabricated resolution metrics. No training on customer data by default; no cross-tenant disclosure or raw secret-bearing logs.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-LEARN-001 — NEXUS-specific knowledge and verified learning records

Dependencies: NXS-OPS-002, NXS-OPS-004.

Maintain a platform-scoped, versioned knowledge base from authorized NEXUS architecture, API contracts, runbooks, releases, known errors and verified resolutions. Preserve source, release applicability, expiry, privacy classification, verification and approval evidence. Capture feedback, actual results and correction labels separately from untrusted inputs and hypotheses. Retrieval at inference time is not model training. Keep tenant data separate; no customer-data training by default. Use approved knowledge and deterministic retrieval without altering production weights.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-INFER-001 — Provider-neutral CPU-only owner inference and bounded retrieval

Dependencies: NXS-OPS-003, NXS-LEARN-001.

Implement an optional replaceable local CPU-only inference adapter for platform Owner AI using the existing provider-neutral boundary; candidates Qwen3.5-4B GGUF Q4_K_M and Qwen3-1.7B GGUF Q4_K_M with llama.cpp. Keep model and quantization selection provisional. Use text-only bounded context, scoped versioned retrieval over approved NEXUS knowledge, PostgreSQL-backed durable memory, deterministic actions and existing NATS jobs where appropriate. No new mandatory GPU, paid API, vector service or foundation-model training. Validate typed outputs independently of model behavior; deterministic/manual fallback remains available.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Inject stale/duplicate telemetry, missing financial inputs, conflicting inventory, rejected read scope, expired knowledge and inference timeout. Assert correct freshness, evidence lineage, no cross-tenant content, no fabricated zero, no side effect. Record baseline metric overhead and exact receipt reconciliation. Native CPU performance is P28, not this phase.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 10 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
