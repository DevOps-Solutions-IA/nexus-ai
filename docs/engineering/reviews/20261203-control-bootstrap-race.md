# First-use control bootstrap race — corrective review

Status: isolated corrective candidate; not P21/P22 reclosure, full gate or merge. Baseline fa12ffcd04fe82621af584f5b946f14f7650b1dc.

PR80 integration job 143969865638 exposed pk_compliance_controls and an unrelated SIP readiness HTTP ReadTimeout. PR81 job 143980106065 failed connecting to www.kamailio.org:443 during pinned source download (curl 28); full regression skipped. Both original logs are preserved independently. Neither failure was introduced by planning source changes.

## Root cause and change

Both tenant control/head tables have primary and organization unique constraints. Concurrent first-use insert with conflict target organization_id can raise a primary-key conflict instead of converging. Real PostgreSQL aligned-insert regressions reproduced both. Remove the narrow conflict target only for these bootstrap rows; continue requiring the tenant-scoped locked authoritative row. Preserve RLS, auth, lock ordering, constraints, audit chain and transactional semantics. No schema migration.

## Evidence (scoped; no full-suite claim)

| Run | Tests | Failures | Errors | Skipped | JUnit SHA256 |
|---|---:|---:|---:|---:|---|
| baseline-aligned | 12 | 2 | 0 | 0 | d708f0f2d1bc8e437c681e274b0043f666004fc49408d9defe7fd01e578e06ac |
| patched-compliance | 117 | 0 | 0 | 0 | d9d8f7842d089bc4e419625f71c5d9f958f1fe388fb859dedff3a7fd706d7392 |
| baseline-audit-drained | 12 | 6 | 0 | 0 | 7b5159a912f1ea8f9ef9039b1d989824d37dcb846a7f131ba28b8ecc6e79bb35 |
| patched-audit | 208 | 0 | 0 | 0 | 0d85eb1d07f3cf82ce004982294e3ab998ffab904c666c1d05fa817d28b37d67 |

Original audit reproduction also had a teardown error from gather exiting early; retained in baseline-audit-aligned evidence. The drained variant waits for all contenders and independently reproduced six primary-key failures. No baseline failure was overwritten.

Compliance corrective commit: e816359281c71baa406e37884eb33d9972ce96ed. Audit corrective commit: 3ad02cc19910b4ae496dbc89133f6022cc66be93.

Ruff, formatting, mypy 381 files and staged secret scans passed. Real isolated PostgreSQL/Valkey/NATS compose project nxs-control-race-20261203. No production access.

## Remaining blockers

P22 original candidate cannot reach GO solely on its existing clean-room/CI because the audit race is reproduced. Preserve existing certification and reconcile both corrections into a governed exact successor, with P21 corrective evidence and P22 acceptance, full clean-room, review, all 31 controls and closure CI. Do not silently alter historical READY status or start P23. SIP readiness root cause and full ARM64 verification remain unresolved; PR81 external source outage requires a fresh successful build and regression, not an exemption. Planning PR79–85 must be reconciled and revalidated.

Raw evidence retained locally outside Git; digests of original CI logs:

- job 143969865638: d86e47698fe585d1379bd82d325bdfa415c9a8432398662993c7430ae190b7fc
- job 143980106065: 3dc497ae73470375aeb69f92cdb054786088c00f802ef0b3c0f18c7cdb5a17a4
