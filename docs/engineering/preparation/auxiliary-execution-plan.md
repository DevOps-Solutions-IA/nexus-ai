# Auxiliary execution and continuation register

Owner instruction 2026-12-03: every execution and interruption ends with a durable continuation checkpoint, including the next authorized action. Do not stop at a progress report when independent useful work remains. Never bypass phase admission, pretend a running test passed, or erase previous evidence. This auxiliary register does not create official phases or amend canonical state.

## Auxiliary sequence
| ID | Scope | Last evidenced status |
|---|---|---|
| A01 | Preserve and reconcile all approved specifications | Scoped local PASS, PR87/90 |
| A02 | Permanent agent memory | Scoped local PASS, PR85/90 |
| A03 | Future manifests and phase guides | Scoped local PASS, PR85/90 |
| A04 | Concurrent control and audit bootstrap | Scoped local PASS, PR86/87/90 |
| A05 | P23 detailed design, 17 requirements / 12 packages | Scoped local PASS, PR88/90 |
| A06 | Real SIP compatibility and P22 corrective validation | IN PROGRESS, PR89/90 |
| A07 | Detailed P24-P32 technical designs | PENDING |
| A08 | Unified commercial and technical Master Owner architecture | PENDING |
| A09 | Governed NEXUS fleet and provisioning design | PENDING |
| A10 | Owner AI, verified learning and at least 100 evaluation scenarios | PENDING |
| A11 | API and interface experience contracts | PENDING |
| A12 | Lossless reconciliation and certification of auxiliary work | PENDING |

Five of twelve auxiliary activities have scoped local evidence; 41.67 percent is a count, not an official GO or delivery claim. Designs A07-A11 can be prepared in separate branches without implementing future phase runtime or consuming critical lab resources. A06 corrective work belongs to current P22 acceptance; A12 must preserve all contributions. P23 functional admission requires P22 READY/GO and reconciled approved scope. If P22 closes before auxiliary planning finishes, consult the owner and canonical execution authority; do not create extra blocking phases or bypass P23 entry gates.

## Required end-of-execution checkpoint
For every completed block, paused run, error, handoff or conversation ending, append an immutable dated checkpoint in the relevant PR and, when a durable design or evidence change is committed, link it from repository documentation. Record:
- task Axx and/or official NXS-Pxx, actor, UTC/COL timestamp and status; exact branch, base, head, PR, CI run and lock custody;
- commands or reproducible procedure, actual result counts and scope, failures/skips, artifacts and SHA256 where available; process PID and log path for active work;
- what changed, what remains unchanged, dependencies and blockers; unresolved hypotheses distinguished from confirmed findings;
- next authorized action, ordered after prerequisites, with entry/exit acceptance. An active process is not proof of completion. Never silently restart, overwrite logs, edit old evidence, merge or deploy.
A successor first reads the latest checkpoint, verifies live Git and process state, then resumes; it must not take historical timestamps or progress as current truth. Use existing official lock and phase lifecycle. No autonomous background monitoring is implied by this record.

## Checkpoint — 2026-12-03 05:49:30 UTC / 00:49:30 COL
- Official P22 BUILDING/PENDING in canonical candidate state; operational NO-GO for closure. 22/33 historical READY/GO; P23 PLANNED. Original candidate fa12ffcd04fe82621af584f5b946f14f7650b1dc remains unchanged.
- PR90 exact review candidate a0941ff0212f629f8e9765d194c9e05522bf5fc4 contains PR79-89, 182 requirements and 33 phases. Focused 95/95 local PASS; CI six checks PASS, integration active on observed status. No full successor GO.
- Original VM regression 2897 PASS / 78 FAIL; 91.37% coverage, missing Docker legacy IPAddress in all 78 primary traces. Original log /home/nexusqa/evidence-p22/clean-room.log SHA256 f542b474d123f34f37e6b4514b599a1d3f16d7092c2e41a1c46a6da14cc702d8.
- PR89 real SIP run with distro QEMU 8.2.2: 71 PASS / 36 FAIL, all residual ARM64. Evidence /home/nexusqa/a06-evidence-zNl7Uc; log SHA256 6c3c82578d5f67002c68467c767235fc83c5bed5484e41605236392b22931324. No legacy IPAddress failure in that run.
- Dedicated Hyper-V VM only: after prior suite exited, installed ARM64 binfmt from exact previous green CI image tonistiigi/binfmt@sha256:400a4873b838d1b89194d982c45e5fb3cda4593fbfd7e08a02e76b03b21166f0, QEMU 10.2.3; before/after registration retained. Same fixture images. Two formerly failing ARM64 cases now PASS (25.32 s); favorable evidence, not complete root-cause certification. Full 107-case SIP suite active at 12%, no FAIL observed at checkpoint. VM PID 263984, Windows remote process 56100, evidence /home/nexusqa/a06-qemu10-evidence-bK1RNg. Check actual exit/JUnit/log hashes and all test counts before declaring A06.
- Governed closure worktree still at original SHA with local execution-lock modification. Review candidate is not authorized canonical phase branch; do not copy stale lock from draft or overwrite recovery evidence.
- Next authorized action: retrieve real SIP result; if failure, diagnose exact traces; if all pass, record scoped result and make emulator provisioning reproducible in reviewed clean-room/CI workflow (currently clean-room registers QEMU only after full pytest; earlier green CI image digest must be verified and pinned before tests). Validate exact successor with full matrix, fresh clean-room, CI, P21 corrective disposition, independent review, reconciliation and official two-commit P22 closure. Preserve original failed run. Advance A07-A11 only as isolated design work, then A12; never start P23 runtime before formal GO.
