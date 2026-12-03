# NEXUS Master Control Center — solo-owner and fleet operations

Planning only, authorized 2026-12-02. No production resources created. Target is operation by one principal owner with automation and occasional independent specialists, not guaranteed unattended operation.

## Three distinct objects
| Object | Meaning | Lifecycle authority |
|---|---|---|
| Infrastructure node | NEXUS-owned or contracted physical/virtual compute, with region, architecture, costs, identity, release and workload roles | Future fleet provisioner and immutable deployment controls |
| Logical Cell | Execution boundary with measured service capacity, supported by one or more nodes/workloads | P18 registered Cell and placement; future measured admission |
| Organization | Customer tenant with data isolation, identity, subscription, entitlements and placement | P05/P18/P23 |

Shared control plane, PostgreSQL, cache, event broker, ingress, media and backup dependencies are not automatically replicated by adding a Cell. Node roles and redundancy must be established by P28/P29/P32. A Cell is not a mandatory dedicated server for each customer. Dedicated enterprise resources are a separate contracted option subject to proof and cost approval.

## Illustrative growth example (not certified capacity)
Bootstrap NEXUS via owner-approved infrastructure plan outside the application: control/API, durable data, event/cache, execution and communications workloads. Five nodes are only an example, not a required or proven topology; co-location, redundancy and failure domains must be validated. Keep external recovery access. After launch, a customer signup verifies identity, market eligibility, contract, payment and entitlements, reserves proven capacity and provisions a tenant via existing authorities. If capacity is unavailable, offer waitlist or approved alternative without charging for unavailable service. Repeated requests converge; no new VM per standard customer.

Illustration: Cell A has a certified workload envelope equivalent to 30 standard organizations, 26 assigned, and projected saturation. Sentinel suggests extra execution capacity or a new Cell for future organizations, with headroom and actual workload measurements. A different scenario: the shared PostgreSQL service is nearing its measured connection/IOPS envelope while Cells have room. The recommendation is shared-service capacity or a reviewed architecture change, not another customer Cell. No automatic database relocation, sharding or failover is implied. Same-Cell worker addition must preserve execution fencing and existing placements. New Cells receive newly assigned customers; no silent migration of existing customers.

## Master Owner — commercial and technical views
One authenticated UI shell; backend-enforced grants per action, not universal tenant content access. Business control: customer onboarding, market eligibility, subscriptions, entitlements, invoices/payment reconciliation, costs/margins, partner portfolio, support queues, churn and alerts. Technical control: provider accounts and quota, topology of shared services/Cells/nodes, observed health and releases, measured capacity, costs, backup/restore evidence, incident queue, provisioning plans, deployment/rollback receipts, audit and security. One unified decision inbox for exceptions with severity, ownership, deadlines, scope and evidence. Read-only metrics work without a model. No arbitrary browser/AI secrets or shell.

## Fleet job contract
PLAN -> RESERVE -> APPROVAL -> APPLY -> RECONCILE -> VERIFY -> ADMIT. Failures are durable; ambiguous provider effects enter reconciliation/quarantine, not automatic re-creation. Rollback/compensation is scoped, reviewed and never destroys authoritative data. This is a future contract, not a current state machine. Plans identify target role/Cell, provider/account, region, architecture, resource envelope, release digest, network and secret references, quote expiry, recurring and one-time costs, budget impact, verification and rollback. Separate approved named actions; no unrestricted generic infrastructure tool. A dedicated provisioner performs typed API actions only after server policy and owner approval. Each stage has idempotent identity, bounded concurrency and audit receipts. Provider adapter support/eligibility and safe retry semantics must be proven before live enablement. First bootstrap and emergency recovery remain out-of-band.

## Cost and capacity policy
Free-first and robust-first: verify provider terms, eligibility, actual regional quota, reclaim/expiry, egress, storage, backups, network, taxes and availability. Never bypass quota or assume free capacity. Default free-only; no automatic move to paid. Approval required for costs and material production changes. Prefer safe scheduling and certified utilization headroom, not maximum theoretical tenant count. If free capacity exhausted, pause new admissions or request a costed upgrade. Forecast and compare alternatives with real telemetry and provider quotes. Zero compute charge is not zero operating cost or 100 percent profit: third-party AI/telephony/messaging, payment fees, network, taxes, support and reserves remain. Dedicated workloads, additional redundancy and recovery may justify paid resources. No guaranteed savings or SLA.

## Solo-owner operations and failure cases
Customer self-service, controlled retries, reconciliation, renewal and safe suspension; clear documentation and support handoff. Daily owner summary with exceptions, financial discrepancies, capacity warnings, incidents and backup verification. No routine click approval per normal invoice or tenant operation after certification. Material spends, policy/security changes, release activation and destructive operations require explicit owner decisions with step-up authentication. For owner absence, pause sensitive changes/new admission where needed, keep eligible existing service within certified safe limits and provide incident notification. Document independent recovery access, encrypted off-host backup, tested restore, secure emergency credentials and escalation contacts. A single owner is not independent approval by two people; obtain external expert review where required. Do not promise 24/7 human support, guaranteed zero work or unlimited scale.

The owner assistant and subscriber support/learning cycle extend this operating model through NXS-OPS-001..013 and NXS-LEARN-001..009; see [Owner AI and continuous learning](owner-ai-and-continuous-learning.md). Existing Sentinel and fleet execution authority remain separate.

Owner AI inference competes for actual shared free-tier resources; reserve critical-service headroom and measure native CPU profile before admission. See [free-first inference](free-first-owner-ai-inference.md). No automatic paid fallback.

See [A09 governed provisioner design](../engineering/preparation/A09-fleet-provisioner.md) and [fleet contract register](../engineering/preparation/A09-fleet-contracts.json). Design only; no provider activation.

## Phase ownership
| Phase | New requirements | Evidence target |
|---|---|---|
| P23 | FLEET-001 | Self-service and capacity-aware admission contracts, synthetic reservation until capacity certified |
| P24 | FLEET-002/003 | Fleet topology/inventory, operational summaries and exception queue |
| P25 | FLEET-004 | Durable job/reconciliation state and safe failure behavior |
| P26 | FLEET-005 | Scheduled backups, restore proof, owner recovery |
| P27 | FLEET-006 | Typed provider boundaries and scoped approval/credential tests |
| P28 | FLEET-007/008 | Measured shared service and Cell capacity, costed budget/scale policy |
| P29 | FLEET-009 | Fault injection and no duplicate/unapproved resource effects |
| P30 | FLEET-010 | Backend operations certification, measured owner workload |
| P31 | FLEET-011 | Immutable infrastructure templates, release and runbooks |
| P32 | FLEET-012 | Governed bootstrap and production expansion |
| Frontend | Separate roadmap after backend certification | Master Owner unified commercial and technical control, customer self-service, tested authorized workflows |

This is a future product contract. Existing P18 placement and P20 Sentinel authorities are not expanded retroactively. No provider chosen, production deployment, infrastructure purchase, live automation or frontend implementation is authorized by the planning change.
