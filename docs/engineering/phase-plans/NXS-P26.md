# NXS-P26 — Backup and Disaster Recovery

Implementation guide, not a claim of completed work. Canonical status and branch/dependencies are in the manifest and registry. Verify current state before starting.

## Entry

Read [permanent handoff](../agent-continuity.md), [lifecycle](../../runbooks/phase-lifecycle.md), [manifest](../../../.nxs/phases/NXS-P26.json), [requirements](../../../.nxs/requirements.json) and all relevant ADRs. Reconcile the approved scope, confirm preceding phases READY/GO and preflight PASS, acquire/resume official execution lock.

Read [detailed pre-admission design](../preparation/NXS-P26-implementation-blueprint.md) and [dependency-ordered work register](../preparation/A07-work-packages.json). The register orders actual prerequisites; thematic steps below do not authorize skipping dependencies.

## Ordered implementation and acceptance

### Step 1: Recover authoritative data and financial records

Requirements: NXS-DR-001, NXS-COM-010, NXS-MKT-005, NXS-PAY-005.

Implement: Define encrypted backup manifests, retention, legal holds, jurisdiction and RPO/RTO; include authoritative DB, billing/settlement, identity and event reconciliation; perform isolated restore without production write.

Acceptance: Checksum and encryption validation, restore on fresh environment, replay/ledger reconciliation, no resurrection of revoked/deleted records, measured RPO/RTO.

Canonical requirements:
- NXS-DR-001: Backup and restore
- NXS-COM-010: Commercial data backup and reconciliation
- NXS-MKT-005: Jurisdiction-aware data lifecycle and restore
- NXS-PAY-005: Payment ledger and mandate restoration

### Step 2: Owner continuity and learning recovery

Requirements: NXS-FLEET-005, NXS-OPS-007, NXS-LEARN-003.

Implement: Include fleet inventory/config, emergency recovery access, support and policy history, knowledge/eval lineage, release identities and rollback. Keep independent off-host recovery and safe owner-absence mode.

Acceptance: Model/dashboard unavailable, independent access, restore support records and invalidated lesson handling; no duplicate external effect or leaked secrets.

Canonical requirements:
- NXS-FLEET-005: Solo-owner recoverability and continuity
- NXS-OPS-007: Owner assistant and support continuity
- NXS-LEARN-003: Knowledge and learning lineage recovery

## Reference contracts

- [solo-owner-fleet-operations](../../product/solo-owner-fleet-operations.md)
- [owner-ai-and-continuous-learning](../../product/owner-ai-and-continuous-learning.md)
- [saas-operating-model](../../product/saas-operating-model.md)
- [Product dossier](../../product/README.md) and ADR-0104 through ADR-0108.

## Exit — READY/GO only

Map every requirement to actual code, migration/API where applicable, tests and evidence under .nxs/evidence/NXS-P26. Resolve all mandatory requirements and phase-owned obligations; confirm no omitted scope. Execute all 31 manifest gates, full regression and exact-head CI, semantic and required independent review. Use two-commit closure and fresh-reader verification from lifecycle. On FAIL/unknown keep PENDING/NO_GO, preserve logs and fix root cause. No production action or frontend implementation unless separately authorized at the appropriate stage.
