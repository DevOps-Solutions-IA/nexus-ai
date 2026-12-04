# NXS-P28 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Declare workload mixes, native machine identity, limits, traffic profiles, warm/cold starts, repetitions, sampling windows, resource counters and acceptance thresholds before execution. Measure independent shared service and Cell bottlenecks; 30 standard organizations is a target, not blanket admission. Track CPU, memory, I/O, queue age, connection limits, p95 latency, throughput, fairness, error/timeout, recovery and verified total cost. Capacity reservation must account for headroom and existing workloads. Keep free quota account-wide and measured, quote expiry and budget versioned; unknown cost or quota denies growth. For AI compare deterministic and retrieval-only baselines against provisional Qwen candidates with <=6 GiB total inference-service memory, <=2 OCPU reference, one active request and 4096 total context; predeclare correctness/safety/latency metrics and held-out set. Include peak memory, first-token latency, decode, support workload and whole-platform contention. Native qualification cannot be replaced by QEMU.

## Existing authority inventory

- [src/nexus_ai/cells/admission.py](../../../src/nexus_ai/cells/admission.py)
- [src/nexus_ai/cells/service.py](../../../src/nexus_ai/cells/service.py)
- [src/nexus_ai/sip_edge/runtime.py](../../../src/nexus_ai/sip_edge/runtime.py)
- [src/nexus_ai/telephony/admission.py](../../../src/nexus_ai/telephony/admission.py)
- [src/nexus_ai/agents/runtime.py](../../../src/nexus_ai/agents/runtime.py)
- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)
- [src/nexus_ai/scheduler/service.py](../../../src/nexus_ai/scheduler/service.py)
- [src/nexus_ai/domain/dashboard/service.py](../../../src/nexus_ai/domain/dashboard/service.py)

## Dependency-ordered implementation packages

### 1. NXS-CAP-001 — Thirty organization cell target

Dependencies: NXS-SCALE-001.

Each certified standard cell demonstrates capacity for approximately thirty standard organizations or more.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-CAP-002 — System capacity envelope

Dependencies: NXS-CAP-001, NXS-OBS-002.

Certify declared workload/hardware envelopes across cells, tenants, channels, agents and platform services with measured latency/throughput and finite resource budgets.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-CAP-003 — Backpressure/saturation behavior

Dependencies: NXS-CAP-002.

Prove bounded admission, queues and rejection/degradation under overload, preventing tenant starvation and unbounded fanout; measure recovery after saturation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-COM-012 — Commercial capacity and noisy-neighbor envelope

Dependencies: NXS-COM-008, NXS-CAP-003.

Measure concurrent metering, entitlement decisions, reservations, billing runs and partner queries across certified cells; demonstrate bounded latency, throughput, fairness and correctness at declared resource and plan envelopes. Commercial plans cannot promise unmeasured capacity.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-FLEET-007 — Whole-platform capacity and economic scaling planner

Dependencies: NXS-FLEET-003, NXS-CAP-001, NXS-CAP-002, NXS-CAP-003, NXS-COM-012.

Measure shared control/data plane bottlenecks independently of Cell execution capacity: CPU, RAM, disk, IOPS, queues, connections, media, latency, concurrency, reservations, headroom and provider quota. Produce forecast and costed alternatives for worker, database, cache, messaging, edge and new Cells; never infer 30 tenants as universal capacity. Compare free quota, paid and dedicated options with confirmed eligibility, egress, backup, taxes, overage and recurring total; unknown cost is not zero. Safe admission/waitlist on saturation, no capacity oversell or promise of automatic database sharding.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-MKT-008 — Market and offer capacity qualification

Dependencies: NXS-MKT-003, NXS-COM-012.

Measure actual workload, language/channel latency, provider limits, availability and cost envelopes by candidate region and offer. Test bounded reservations and fairness; no unlimited usage, fixed node count, residency or SLA promise without evidence.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-FLEET-008 — Bounded scaling policy and provider budget

Dependencies: NXS-FLEET-007.

Model approved budgets, free-tier quota and rate/expiry, maximum nodes/jobs, cooldown, forecast and reserve floors, cost alerts, quote validity and owner-visible plan. Free-only default forbids paid resources or automatic free-to-paid conversion; future named preapproved no-cost low-risk actions require separate certification and explicit bounded policy. On quota exhaustion, pause growth or request owner authorization; never create accounts to evade quotas.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-PAY-007 — Payment cost and renewal workload qualification

Dependencies: NXS-PAY-003, NXS-MKT-008.

Measure renewal bursts, provider limits, actual approval rates, total costs, settlement delay and expected risk by payment rail; test price floor at measured volume and stress scenarios. No automatic claim of lowest-cost processor. Measure approved chain observation/finality throughput and effective stablecoin settlement costs.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 9. NXS-OPS-009 — Automation workload and cost envelope

Dependencies: NXS-OPS-003, NXS-FLEET-007, NXS-FLEET-008.

Measure automated support and assistant load, model and tool costs, queue latency, human escalation effort, resolution/reopen outcomes, false resolution and retry rates. Set budgets, headroom and bounded concurrency; degrade to deterministic workflows and waitlist/escalation on saturation. Measure operator workload rather than promise zero work; no automatic paid upgrade or unsupported 24/7 human commitment.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 10. NXS-LEARN-005 — Learning benefit and resource budget

Dependencies: NXS-LEARN-001, NXS-OPS-009.

Compare retrieval-only, deterministic workflows and optional fine-tuning using representative held-out NEXUS tasks, correctness, evidence grounding, false resolution, safety, latency, cost and owner workload. Bound learning jobs, token/compute/storage budgets and training cadence; no provider training assumed available or free. Prefer verified knowledge updates when sufficient.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 11. NXS-INFER-002 — Free-tier CPU inference envelope and candidate evaluation

Dependencies: NXS-INFER-001, NXS-LEARN-005, NXS-OPS-009, NXS-FLEET-008.

Require a measured feasible CPU-only profile on actual eligible no-cost infrastructure, including whole-platform quota and competing workloads. Benchmark native AMD64 and ARM64 where admitted, starting with 2 OCPU, 6 GiB total inference-service memory ceiling, one concurrent request, 4096-token total context, bounded output and queue; these are proposed test limits, not measured feasibility. Include weights, KV/recurrent state, runtime, retrieval/embedding if colocated, peak RSS/cgroup memory, cold start, TTFT, decode speed, p95 completion latency, sustained load, disk/egress and cost. Compare at least 100 synthetic/authorized NEXUS tasks across diagnostic, fleet, commercial, support and authority/security scenarios with held-out tests; predeclare acceptance criteria, deny unauthorized actions regardless of model score. Test fallback with smaller model loaded instead of simultaneously, then deterministic/manual operation. No assumption of free provider capacity, GPU or guaranteed SLA; no auto upgrade, paid API, quota circumvention or model training job on production free nodes.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Run sustained native workloads, noisy neighbors, saturation and recovery, renewal bursts, quota exhaustion, unknown cost and bounded fallback. Evaluate at least 100 NEXUS scenarios plus separate held-out/adversarial cases. Record raw measurements, hardware/image/model digests, costs, tested envelope and rejected claims. No auto paid fallback or unsupported service-level promise.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 11 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
