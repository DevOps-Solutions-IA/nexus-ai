# NXS-P32 — Production Deployment

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P32.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P32-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Governed bootstrap and deployment

Requirements: NXS-DEPLOY-001, NXS-DEPLOY-002, NXS-COM-016, NXS-FLEET-012.

Implement: Obtain explicit owner authorization and approved immutable P31 artifact, topology/actual free quota, backup and independent recovery access. Stage bootstrap, verify node identities, health, migration and isolation before admission. Separate shared services, Cells and organizations.

Acceptance: Pre/post checks, smoke/rollback, recovery evidence, no unapproved spending or silent tenant movement. Failed attempt preserved; do not claim live GO without proof.

Canonical requirements:
- NXS-DEPLOY-001: Governed production deployment
- NXS-DEPLOY-002: Post-deployment verification and rollback
- NXS-COM-016: Commercial deployment and operational verification
- NXS-FLEET-012: Governed bootstrap and fleet expansion in production

### Step 2: Controlled market and payment admission

Requirements: NXS-MKT-012, NXS-PAY-011, NXS-STABLE-005.

Implement: Enable only approved market/provider/method/currency and contractual/compliance evidence; live smoke and settlement reconciliation with authorized test recipients/accounts; otherwise keep disabled.

Acceptance: Actual eligibility, provider receipts and reconciliation, no duplicate charges, no customer outreach without approval.

Canonical requirements:
- NXS-MKT-012: Controlled market activation and launch admission
- NXS-PAY-011: Payment provider admission per market
- NXS-STABLE-005: Controlled stablecoin method activation

### Step 3: Progressive operations and inference activation

Requirements: NXS-OPS-013, NXS-LEARN-009, NXS-INFER-006.

Implement: Default observe/recommend; activate certified routine actions, support channels, bounded learning and pinned CPU inference only with owner-approved budgets, measured capacity and rollback. No automatic paid fallback, self-modification or live training.

Acceptance: Actual node resource/latency health and fallback, audited pilot, no unauthorized effects, stop controls and rollback. Frontend/customer launch separate acceptance.

Canonical requirements:
- NXS-OPS-013: Controlled activation of AI-assisted operations
- NXS-LEARN-009: Controlled continuous-learning activation
- NXS-INFER-006: Authorized free-first inference activation

## Reference contracts

- [0018-artifact-deployment](../../adr/0018-artifact-deployment.md)
- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [frontend-experience](../../product/frontend-experience.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P32. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
