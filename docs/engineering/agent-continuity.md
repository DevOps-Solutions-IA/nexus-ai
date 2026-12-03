# Permanent engineering handoff

Owner decision, 2026-12-02: all agents implement the complete approved scope, one phase at a time, with strict READY/GO and no invented evidence. GitHub, Git history and canonical NXS state are authoritative; private agent memory is not.

## Mandatory workflow
1. Fetch authorized remotes; inspect branches, exact SHAs, PRs, CI, dirty worktrees, running processes and existing evidence. Preserve all previous changes and failures. Never restart a completed task, reset or overwrite other work, force-push or merge blindly.
2. Read AGENTS.md, project-state, phase-registry, requirements, readiness, deferred-obligations, execution policy/lock and manifest under .nxs. Read [phase execution index](phase-plans/README.md), active phase guide, product dossier, ADRs, relevant source and tests. Derive current status from actual evidence; no frozen percentage.
3. Reconcile all approved scope (PR chain below) before P23 or later. Report phase, SHA, branch, dependencies, mapped requirements, tests, lock, blocker and next action. Run make nxs-validate-repo, make nxs-preflight PHASE=<id>; start the canonical next eligible phase using make nxs-start PHASE=<id> ACTOR=<agent>, or resume active work with valid lock. Recover expired locks only through official workflow.
4. Before coding, map each requirement to existing authority, implementation files/API/schema, permissions, state transitions, migrations, idempotency/concurrency, failure behavior, telemetry, tests and evidence. Resolve detailed design and threat/failure matrices in the owning phase. Reuse existing authorities; no parallel replacement or cosmetic bypass. Implement only current-phase scope. New requirements require approved plan and exact manifest mapping, not silent omission.
5. Preserve failures and fix root causes. No weakened assertions, skipped mandatory tests, fixed sleeps as concurrency proof, lowered coverage or fabricated evidence. Run full local matrix, real service integration, security scans, migration and multiarch checks as required. Native performance is not QEMU functional evidence.
6. Stage A: immutable implementation candidate, full local checks, exact-head GitHub CI, semantic and required independent review. Stage B: official VALIDATING transition, full gate and complete quality matrix, requirement-level evidence, make nxs-close PHASE=<id> IMPLEMENTATION_COMMIT=<sha>, separate closure commit and exact-head green CI. Verify all mandatory gate keys and evidence, not merely exit code. Never mark unimplemented work VALIDATED. Confirm fresh reader sees READY/GO and the next eligible phase. Stop at closure; continue under owner instructions. No main merge or production deployment without explicit owner authorization.
7. If blocked, retain PENDING/NO_GO, record exact failure and corrective action. Resolve or register legitimately deferred obligations with owner phase, blocking impact and evidence expectation; no deferral of a mandatory phase requirement to manufacture GO.
8. Every handoff records actor/date, phase/status, branch/base/head/closure SHA, PR and CI run IDs, actual tests/gates counts and failures/skips, requirement evidence, worktree/lock custody, active processes/logs, pending obligations, migration/rollback and next authorized action. Store in phase evidence and PR; no secrets or real customer content.

## Auxiliary work and mandatory continuation

Read [auxiliary execution and continuation register](preparation/auxiliary-execution-plan.md) for A01-A12 and the latest documented checkpoint. Every execution, interruption and handoff must end with the next authorized action, prerequisites, exact candidate, real evidence and unresolved blockers. Record it in the relevant PR; verify live state before resumption. Auxiliary planning does not admit a future official phase or waive READY/GO.

## Historical checkpoint: approved expansion custody
Observed 2026-12-02, not a claim of current status. Fetch fresh refs. PR78 is P22 candidate; PR79-84 are stacked planning deltas. Reconcile them and this continuity change onto the eventual authorized continuation without restoring stale P22 state, losing fixes, or merging a draft blindly. Current expanded planning has 182 requirements and 33 phases. P00-P21 READY/GO on candidate; P22 BUILDING/PENDING, not closure.
| PR | Observed SHA | Scope |
|---|---|---|
| [78](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/78) | fa12ffcd04fe82621af584f5b946f14f7650b1dc | P22 candidate; CI 7/7, not closure |
| [79](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/79) | da4bf3bf0de9991b6e74fccebfc84937a4e0532b | Commercial |
| [80](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/80) | 37b4b85df82008b9500795bafd80f1c71cd9736f | SaaS / frontend |
| [81](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/81) | ce95b180ae1ddb5fe052d4de922b88a571623f88 | Markets / payments / stablecoins |
| [82](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/82) | b6a76213339f971daafbb85b78c4616c5f1c11e3 | Single owner / fleet |
| [83](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/83) | e793c6c97974dcce828acd29111d017856a17adc | Owner AI / support / learning |
| [84](https://github.com/DevOps-Solutions-IA/nexus-ai/pull/84) | 1e5746da8eeb94ef7db9d1b137f01595192aab71 | CPU-only inference |

Observed integration FAIL on PR80/81; PR82-84 checks incomplete. Diagnose actual failed jobs; do not assume infrastructure-only failure. P22 clean-room and independent review outstanding in previous record; inspect fresh evidence rather than restart active run. All changes remain drafts until reviewed, green and authorized. Preserve prior security, SIP, governance and local reconciliation work.

## Permanent product decisions
Single owner, maximum certified routine automation; unified commercial/technical Master Owner, customer self-service, support, feedback, verified learning, fleet expansion and bounded CPU-only inference. Nodes, Cells, tenants distinct; no automatic tenant relocation. Free-first and no unauthorized spend or quota bypass. AI is replaceable bounded reasoner, not root: typed domain executors, evidence, explicit material-change approval, no self-approved code or live weight mutation, no customer-data training by default. Frontend follows backend certification with separate approved plan and acceptance; all public, tenant, partner, owner and technical/AI/support views remain in scope. No live provider/market or production-readiness claim from planning. See docs/product/README.md and ADR-0104 through ADR-0108.
