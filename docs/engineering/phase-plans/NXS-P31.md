# NXS-P31 — GitHub Release

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P31.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P31-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Immutable release package

Requirements: NXS-RELEASE-001, NXS-COM-015, NXS-MKT-011, NXS-PAY-010, NXS-FLEET-011, NXS-OPS-012, NXS-LEARN-008, NXS-INFER-005.

Implement: Build reproducible pinned multiarch artifacts and manifests, schema compatibility, SBOM/provenance/signatures as policy requires, provider procurement and market/operator docs, typed fleet plans and rollback, versioned knowledge/actions and exact model/runtime hashes; no weights or secrets in Git.

Acceptance: Digest reproduction and integrity, install/upgrade/rollback rehearsal, license/notice verification, reviewed manifests, exact release identity and authorized publication; no deployment.

Canonical requirements:
- NXS-RELEASE-001: Reproducible immutable backend release
- NXS-COM-015: Commercial release and operator documentation
- NXS-MKT-011: Market onboarding and commercial release package
- NXS-PAY-010: Payment procurement and release package
- NXS-FLEET-011: Immutable infrastructure templates and operator package
- NXS-OPS-012: Versioned operational knowledge and automation release package
- NXS-LEARN-008: Versioned knowledge and optional model artifacts
- NXS-INFER-005: Pinned model and local runtime supply-chain package

## Reference contracts

- [0018-artifact-deployment](../../adr/0018-artifact-deployment.md)
- [free-first-owner-ai-inference](../../product/free-first-owner-ai-inference.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P31. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
