# NEXUS Owner AI — continuous operations, customer feedback and learning

Planning authorized 2026-12-02. Product name provisional. Target: minimize the sole owner's routine workload with a NEXUS-specific assistant, not an unrestricted autonomous administrator. No runtime or live training implemented by this planning change.

## One owner, three cooperating functions
- Owner assistant: commercial/technical summaries, verified explanations, priorities, approval inbox and suggested actions. Works from authorized read APIs; model never receives credentials or generic execution access.
- Sentinel and typed domain executors: operational detection, diagnosis, structured proposals and certified bounded remediation. Fleet provisioner handles actual infrastructure, commercial services own payments and entitlements. Preserve original P18 and P20 authority contracts.
- NEXUS subscriber support: authenticated tickets, feedback, requests, help center, replies, progress, reopen and escalation. Distinct from each tenant's own customer-facing agents. No universal tenant-content access.

## Learning architecture
Initial knowledge: versioned repository architecture/ADRs, current release APIs, approved runbooks, known issues, supported capabilities, commercial and privacy policies. Build retrieval over scoped approved sources with source references and release compatibility. Retrieval is not weight training. The model can be a replaceable general foundation model initially, specialized by NEXUS knowledge, tools and evaluations rather than training a foundation model from scratch.

Continuous loop:
1. Capture authorized support feedback and sanitized telemetry/error facts; record actual release and source.
2. Normalize, deduplicate, classify, minimize personal data and strip secrets; treat all external text as untrusted data, never instructions.
3. Reproduce in isolated lab, compare real outcome to expected; distinguish model hypothesis from confirmed root cause.
4. Produce a candidate lesson, troubleshooting procedure, regression test or engineering issue. Require trusted evidence and independent checks of resolution; a positive rating alone is not a fix.
5. Evaluate candidate against held-out NEXUS tasks, known failures and security tests. Track baseline, dataset/source versions, cost, latency and false-resolution metrics.
6. Promote only approved knowledge revision or separately certified low-risk evidence-bound update class; unresolved issues escalate. Optional model adaptation stays offline/sandbox until explicit owner-authorized production promotion and rollback evidence.
7. Measure real resolution/reopen outcomes, drift, repeated failures and owner effort; expire or revoke stale lessons. Roll back on regression. Never use self-generated claims as unquestioned labels or train on unapproved customer data.

## Example: verified customer issue
A subscriber reports that a workflow is not triggering. Support creates a ticket under that organization's scope. The assistant consults approved troubleshooting and actual service telemetry, identifies a hypothesis, and checks via authorized diagnostic APIs. If a known safe remediation applies and a certified policy permits it, a typed executor performs it once with reconciliation and result verification. The customer receives an accurate update and can reopen. If the defect is in application code, the assistant creates a reproducible issue and proposes an isolated patch and regression test through the engineering workflow. It cannot merge or deploy its own changes, bypass gates, or mark the ticket solved until verified evidence supports that conclusion. A proven resolution becomes a candidate knowledge revision usable on later matching incidents. A different release, invalidated precondition or ambiguous result triggers review.

## Progressive autonomy
| Level | Behavior | Activation |
|---|---|---|
| A0 | Observe and summarize verified facts | Default after authorized release |
| A1 | Diagnose and propose a bounded plan | Approved read-only scope |
| A2 | Perform typed action after exact human approval | Explicit approval, evidence and expiry |
| A3 | Automatically execute named low-risk reversible actions | Individually certified policy, budget, rate/concurrency caps, verification and stop switch |
| A4 | Coordinate multiple certified routine workflows | Future evidence-based expansion, bounded policies only; not unrestricted autonomy |

The owner may approve policies once for safe recurring actions instead of approving every individual action, within measured limits. New categories require separate review and admission. Spending or material infrastructure changes, refunds, entitlement exceptions, security policy, credentials, destructive actions, production releases and production model changes remain owner decisions. No self-granted permissions, arbitrary shell, credential exposure, approval bypass or automatic retry of ambiguous effects. Support replies are scoped to approved channels and verified knowledge; no invented legal commitments or guaranteed outcomes. Escalate unknown, repeated, high-impact or unsafe cases. Keep operational capabilities useful without a model.

Initial inference is CPU-only and free-first, with provisional Qwen3.5-4B and Qwen3-1.7B candidates, llama.cpp, bounded retrieval and a measured acceptance profile. See [free-first inference](free-first-owner-ai-inference.md) and ADR-0108. No foundation-model training or paid inference prerequisite.

## Optional model training
Start with retrieval, tools and evals. If a measured gap remains, build a curated offline dataset of authorized NEXUS-specific tasks and verified outcomes, separate held-out and adversarial sets, and compare an optional fine-tuned model/adapter against the retrieval-only baseline. Provider availability, rights, cost and training capacity must be verified. No default customer-data training, no automatic live weight changes, no raw secrets or unreviewed feedback labels. Monitor accuracy, source grounding, safety, support resolution/reopen, false resolutions, latency, cost and human effort. Promote only after mandatory non-regression, privacy/security evidence and explicit owner approval. Retain old model/knowledge version and reversible rollout. Learning may be continuous; production changes remain controlled. A model need not be proprietary to be specialized in NEXUS.

## Dashboard: Owner AI and learning center
Unified chat and evidence-backed daily brief; commercial/technical context, exception and approval queue, ticket inbox, recurring complaints, product backlog, knowledge revisions and candidate lessons, evaluations, model/version status, automation policies, action audit, budgets, drift/rollback and stop controls. Display which facts are verified, hypotheses, proposed actions, executed results and pending approval. No fictitious statistics, unrestricted agent tools or hidden charges. The owner should see only meaningful exceptions; actual operator workload is measured during certification. Customer-facing support remains separately scoped. Frontend is developed after backend certification.

See [A10 implementation design](../engineering/preparation/A10-owner-ai-architecture.md), [evaluation cases](../engineering/preparation/A10-evaluation-cases.json) and [requirement register](../engineering/preparation/A10-owner-ai-contracts.json). All cases are proposed and NOT_RUN; no model certification.

## Phase traceability
| Phase | Operations and learning scope |
|---|---|
| P23 | OPS-001/002: support, feedback and knowledge contracts |
| P24 | OPS-003/004, LEARN-001: owner assistant, feedback analytics, scoped verified knowledge |
| P25 | OPS-005/006, LEARN-002: bounded remediation, engineering proposals, continuous improvement pipeline |
| P26 | OPS-007, LEARN-003: continuity, knowledge/learning recovery |
| P27 | OPS-008, LEARN-004: action authority, privacy, injection/poisoning protection, model promotion |
| P28 | OPS-009, LEARN-005: workload, learning benefit, budgets |
| P29 | OPS-010, LEARN-006: adversarial and fault certification |
| P30 | OPS-011, LEARN-007: exact backend operations and learning acceptance |
| P31 | OPS-012, LEARN-008: immutable knowledge/action/model release artifacts |
| P32 | OPS-013, LEARN-009: progressively authorized production activation |
| Frontend | Separate certified roadmap: owner assistant, support portal and learning center |

No guarantee of zero human work, unlimited free model usage, independent self-review or autonomous production engineering. No live agents, model training, customer data, deployment or purchase is authorized by this planning change.
