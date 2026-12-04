# NXS-P24 — Observability

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P24.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P24-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Telemetry and commercial reconciliation

Requirements: NXS-OBS-002, NXS-COM-008, NXS-MKT-003, NXS-PAY-003.

Implement: Instrument existing APIs/services and durable receipts with bounded cardinality, redacted correlation IDs, measured costs and reconciliation; define SLOs with actual evidence.

Acceptance: Real telemetry propagation, secret redaction, missing/stale metrics, reconciled vs estimated values and alert deduplication.

Canonical requirements:
- NXS-OBS-002: End-to-end observability
- NXS-COM-008: Commercial telemetry and reconciliation alerts
- NXS-MKT-003: Market economics and service-level evidence
- NXS-PAY-003: Payment net yield and reconciliation metrics

### Step 2: Fleet inventory and owner operations

Requirements: NXS-FLEET-002, NXS-FLEET-003, NXS-OPS-003, NXS-OPS-004.

Implement: Represent node, workload, Cell, Organization and shared services separately; inventory desired/observed state, owner exception inbox, authorized summary APIs and feedback links; no arbitrary cross-tenant access.

Acceptance: Inventory drift, stale heartbeat, correct role scope, no false resolved claims, deterministic dashboard when model unavailable.

Canonical requirements:
- NXS-FLEET-002: Global fleet inventory and resource identity
- NXS-FLEET-003: Solo-owner exception center and service operations
- NXS-OPS-003: Master Owner AI assistant and unified decision inbox
- NXS-OPS-004: Feedback-to-product improvement analytics

### Step 3: Knowledge and local CPU inference

Requirements: NXS-LEARN-001, NXS-INFER-001.

Implement: Use approved versioned NEXUS corpus, bounded retrieval, existing provider-neutral boundaries and PostgreSQL durable records; optional llama.cpp local adapter, candidate Qwen models, schema-validated proposals, no execution authority or live provider admission.

Acceptance: Mock and isolated local adapter contract, prompt bounds, model unavailable fallback, evidence grounding, retrieval isolation; native resource proof belongs to P28.

Canonical requirements:
- NXS-LEARN-001: NEXUS-specific knowledge and verified learning records
- NXS-INFER-001: Provider-neutral CPU-only owner inference and bounded retrieval

## Reference contracts

- [saas-operating-model](../../product/saas-operating-model.md)
- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [nxs-p20-sentinel-design](../nxs-p20-sentinel-design.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P24. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
