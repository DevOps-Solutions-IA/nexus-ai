# NXS-P22 — audit closure and resumption

Read canonical [manifest](../../../.nxs/phases/NXS-P22.json), [audit design](../nxs-p22-audit-design.md), [ADR-0103](../../adr/0103-audit-platform-authority.md), [permanent handoff](../agent-continuity.md) and all existing P22 evidence. P22 is the active candidate at the historical 2026-12-02 checkpoint; verify current state, do not restart or overwrite work.

1. Reconcile candidate SHA, branch, existing tests, independent review, active clean-room and logs; preserve all earlier worktrees and outstanding differences. Exact PR78 head fa12ffcd04fe82621af584f5b946f14f7650b1dc had green CI; not GO.
2. Map NXS-AUDIT-002 to every acceptance criterion and producer coverage. Verify tenant forced RLS and separate platform authority, bounded provenance, immutable append/replay conflict, tamper-evident integrity, safe migrations, concurrency and failure semantics. Do not grant arbitrary cross-tenant log access.
3. Complete independent semantic review and actual clean-room/multiarch and mandatory quality matrix. Fix any failures, rerun affected full gates; bind results to exact implementation SHA. Preserve historic test counts separately.
4. Coordinate canonical feature branch and official lock, transition VALIDATING via official script, run full gate and closure, separate closure commit and green exact-head CI. Reconcile all future planning PRs without losing P22 evidence/state; P23 is blocked until P22 READY/GO and approved scope integrated.

No production or main merge authorization is conveyed here. No test results fabricated.
