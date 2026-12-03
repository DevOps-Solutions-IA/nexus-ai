# NXS-P26 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Define recovery sets by authority: PostgreSQL transaction-consistent snapshot and log position, approved release/config manifests, durable event cursors and reconciliation references, knowledge/approval lineage and financial ledger. Treat cache as reconstructible only after proving its actual semantics. Encrypt off-host copies with separated recovery access, authenticated manifests, checksums, retention and jurisdiction. Record source release, schema, backup timestamp, key reference (not key), consistency position and deletion/revocation watermark. Restore to isolated network with external dispatch disabled; reconcile authoritative provider receipts and tombstones before admitting traffic. Verify financial balances, event identity, RLS, tenant placement, revocations and known good knowledge revision. RPO/RTO thresholds must be declared and approved before timed restore, not guessed afterward. Keep owner emergency access independent of model/dashboard.

## Existing authority inventory

- [src/nexus_ai/domain/registry.py](../../../src/nexus_ai/domain/registry.py)
- [src/nexus_ai/infrastructure/database.py](../../../src/nexus_ai/infrastructure/database.py)
- [src/nexus_ai/infrastructure/event_outbox.py](../../../src/nexus_ai/infrastructure/event_outbox.py)
- [src/nexus_ai/domain/audit/models.py](../../../src/nexus_ai/domain/audit/models.py)
- [src/nexus_ai/domain/platform_audit/models.py](../../../src/nexus_ai/domain/platform_audit/models.py)
- [src/nexus_ai/domain/compliance/models.py](../../../src/nexus_ai/domain/compliance/models.py)
- [src/nexus_ai/compliance/service.py](../../../src/nexus_ai/compliance/service.py)
- [src/nexus_ai/cells/service.py](../../../src/nexus_ai/cells/service.py)
- [src/nexus_ai/core/config.py](../../../src/nexus_ai/core/config.py)

## Dependency-ordered implementation packages

### 1. NXS-DR-001 — Backup and restore

Dependencies: NXS-RES-002.

Encrypted backups and regularly tested restores meet declared recovery objectives.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-COM-010 — Commercial data backup and reconciliation

Dependencies: NXS-COM-009, NXS-DR-001.

Restore plan revisions, subscriptions, usage, entitlements, ledger, payment reconciliation and partner delegations consistently; verify financial balances, receipts and immutable audit history against declared RPO/RTO. Test encrypted backups and safe replay without duplicate charges.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-MKT-005 — Jurisdiction-aware data lifecycle and restore

Dependencies: NXS-MKT-004, NXS-COM-010.

Prove backup and restore preserve approved region, processor, retention, legal hold, privacy request and deletion policies, with reconciliation of restored records and financial/audit retention exceptions. No unauthorized regional copy or resurrection of data lawfully deleted. Document recovery objectives and approved transfer mechanisms.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-PAY-005 — Payment ledger and mandate restoration

Dependencies: NXS-PAY-004, NXS-MKT-005.

Prove restoration of invoice/payment/refund/dispute/fee ledger and approved mandate references, reconcile external settlements, preserve revocations and legal retention; no replayed charges or stored card credentials. Restore read-only chain reconciliation cursors and treasury references without exposing signing material or reissuing transfers.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-FLEET-005 — Solo-owner recoverability and continuity

Dependencies: NXS-FLEET-004, NXS-DR-001, NXS-PAY-005.

Automate approved backup schedules, freshness alerts, isolated restore verification and owner-visible recovery evidence for authoritative state, fleet inventory, configs and financial records. Document offline access and recovery kit, encrypted independent backup, emergency access with strong authentication and expiry, incident contacts and owner-unavailable safe degradation. No unreviewed destructive restore or same-host-only backup assumption.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-OPS-007 — Owner assistant and support continuity

Dependencies: NXS-OPS-005, NXS-FLEET-005, NXS-DR-001.

Restore support records, knowledge revisions, approval/policy history, issue links and operational job receipts; reconcile uncertain actions without replay or duplicate messages. Maintain deterministic/manual support and fleet recovery access when the model or dashboard fails. Preserve revocations, deletion and legal holds. Test owner unavailable safe mode, independent recovery and escalation.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-LEARN-003 — Knowledge and learning lineage recovery

Dependencies: NXS-LEARN-002, NXS-OPS-007.

Preserve approved knowledge revisions, dataset manifests, eval results, model version and rollback pointers, retention and deletion obligations during backup/restore. Revoke stale or poisoned lessons and quarantine dependent artifacts; restore cannot reactivate revoked knowledge or models. Never store provider or customer secrets in training data.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Perform full isolated restore, corrupted/missing backup rejection, key-unavailable escalation, stale policy/knowledge rejection, deletion/hold reconciliation, duplicate external receipt replay and owner-unavailable recovery. Record measured RPO/RTO, reconciliation counts, hash verification and rollback. Never restore over production during tests.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 7 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
