# NXS-P28 — Capacity Certification

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P28.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P28-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Measure real system capacity

Requirements: NXS-CAP-001, NXS-CAP-002, NXS-CAP-003, NXS-COM-012, NXS-MKT-008, NXS-PAY-007.

Implement: Use representative workloads and native hardware; benchmark Cell target and shared DB/cache/NATS/SIP/edge, commercial renewal and noisy neighbors. Set measured envelopes and admission/backpressure; 30 standard orgs is target not guarantee.

Acceptance: Sustained load, p95 latency, errors, resource headroom, concurrency, saturation/recovery and tenant fairness, real workload cost.

Canonical requirements:
- NXS-CAP-001: Thirty organization cell target
- NXS-CAP-002: System capacity envelope
- NXS-CAP-003: Backpressure/saturation behavior
- NXS-COM-012: Commercial capacity and noisy-neighbor envelope
- NXS-MKT-008: Market and offer capacity qualification
- NXS-PAY-007: Payment cost and renewal workload qualification

### Step 2: Economic fleet growth

Requirements: NXS-FLEET-007, NXS-FLEET-008.

Implement: Forecast independent shared-service and Cell bottlenecks from telemetry; cost alternatives with real provider quota/terms, region and approved budget. Free-only default, waitlist when no eligible capacity.

Acceptance: Cost unknown, quota expiry/exhaustion, cooldown, no oversell or paid upgrade, provider terms and plan approval.

Canonical requirements:
- NXS-FLEET-007: Whole-platform capacity and economic scaling planner
- NXS-FLEET-008: Bounded scaling policy and provider budget

### Step 3: Owner AI performance and learning benefit

Requirements: NXS-OPS-009, NXS-LEARN-005, NXS-INFER-002.

Implement: Run >=100 NEXUS scenarios and separate held-out/adversarial evals; predeclare quality/latency/safety criteria. Compare Qwen3.5-4B and Qwen3-1.7B GGUF on llama.cpp CPU-only; initial 2 OCPU, 6 GiB inference, 4096 total context, one active request. Measure whole-system free budget, not theoretical weights.

Acceptance: Native AMD64/ARM64 where admitted, peak memory, TTFT, p95, throughput, queue, fallback and cost; compare retrieval baseline and optional offline training only if justified. No critical safety failure accepted.

Canonical requirements:
- NXS-OPS-009: Automation workload and cost envelope
- NXS-LEARN-005: Learning benefit and resource budget
- NXS-INFER-002: Free-tier CPU inference envelope and candidate evaluation

## Reference contracts

- [nxs-p18-cell-scaling-design](../nxs-p18-cell-scaling-design.md)
- [nxs-p19-sip-edge-scaling-design](../nxs-p19-sip-edge-scaling-design.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P28. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
