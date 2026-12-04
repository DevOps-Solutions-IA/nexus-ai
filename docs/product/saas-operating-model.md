# SaaS technology and operating model

Target architecture, not a deployed topology. See ADR-0008, 0009, 0014, 0017, 0018, 0099, 0100, 0103 and 0104. Existing ADRs and canonical NXS evidence take precedence.

## Logical architecture
```text
Public site / organization workspace / partner / platform administration (future UI)
                              |
              Authenticated bounded API / control plane
     Identity + RBAC + org configuration + placement + audit authority
            Commercial catalog + subscriptions + quota authority (P23)
                              |
            Explicit registered organization -> assigned Cell
            Governed AI agents / tools / workflow / human operations
      Messaging / SIP edge / Asterisk / voice / external system adapters
                              |
  PostgreSQL durable authority | Valkey acceleration | NATS + JetStream
      Metrics / tracing / logs | backups / restore | release artifacts
```

Control plane and execution plane are logical boundaries, not a claim of separate physical clusters. PostgreSQL remains authoritative for durable correctness; cache and events cannot grant ownership or authorization. Tenant-owned tables require forced RLS and non-bypass runtime role. Platform-global administration has separate bounded authority and audit, not arbitrary customer data access. Partner delegation does not change tenant identity.

## Infrastructure classification
| Layer | Components / role | Phase ownership / readiness caveat |
|---|---|---|
| Edge and identity | Future HTTPS ingress, trusted tenant context, identity/RBAC, OTP | P02/P03/P10; external ingress deployment P32 |
| Control plane | Organization provisioner, dashboard schema, cells, audit, commercial APIs | P05/P18/P22/P23; no visual frontend yet |
| Execution | AI runtime, tools, workflows, scheduler, campaigns, human handoff | P07/P08/P13–P17; bounded claims and provider effects |
| Channels | WhatsApp/email/SMS adapters, Asterisk/ARI, Kamailio SIP, ElevenLabs abstraction | P09/P11/P12/P19; live provider and network certification separate |
| Data | PostgreSQL, Valkey, NATS/JetStream, migrations | P01/P02/P04; P26 restore and P29 recovery must be proven |
| Reliability | Sentinel, compliance, audit, telemetry, recovery, hardening | P20–P27; constrained authority, not autonomous unrestricted infrastructure control |
| Delivery | OCI images AMD64/ARM64, CI, release, orchestrator target | P00/P01/P27/P31/P32; Nomad/fleet deployment remains target |

P18 supports initial durable organization placement and suspension/reactivation within the same Cell. Live relocation, sharding and automatic cross-cell reassignment are not implemented guarantees; do not infer them from multi-node topology or P29 title. P28 measures capacity, including the existing approximately 30-standard-organization cell target; this is not a tenant limit or proven capacity. Separate lab/staging/production credentials, networks and data. No shared customer secrets, no testing against real contacts or real charges.

## Operations and cost management
Maintain a node/service inventory, environment ownership, release SHA/digest, region, resource envelopes, provider dependencies, quotas, cost and recovery responsibility. Derive physical sizing only after actual benchmarks. Free-tier infrastructure is a budget goal, not an SLA or assumption of unlimited availability. Evaluate acceptable provider terms and exit plans, capacity/availability risks, costs for compute, data, network and external AI/telephony/messaging, and seek owner approval for spending. Do not assign fixed VM counts or promise regions before P28–P32 proof.

Roles are operational functions, not invented staff: platform administrator, release approver, security reviewer, support operator, commercial administrator, billing reconciler, organization owner and delegated partner. Enforce least privilege and separation of duties; log privileged changes and financial adjustments. Support access must be explicitly scoped and time-limited; avoid viewing tenant contents by default. Define incident severity, escalation, communication, backup verification and change management. Publish response windows only after staffing and tested runbooks. Define SLA vs internal SLO, recovery time and recovery point objectives during P24–P29; use measurements rather than speculative numbers.

The target is a single-owner operation with independently recoverable infrastructure bootstrap, typed fleet provisioning, capacity-aware tenant admission and automated routine tasks. A logical Cell, compute node and customer Organization are distinct. Shared-service growth must be evaluated independently. See [single-owner fleet operations](solo-owner-fleet-operations.md) and [ADR-0106](../adr/0106-governed-fleet-and-single-owner-operations.md).

Future owner assistant, subscriber support, bounded remediation and verified continuous learning are governed by [ADR-0107](../adr/0107-owner-ai-support-and-continuous-learning.md) and [Owner AI and continuous learning](owner-ai-and-continuous-learning.md). No automatic production model or code changes.

## Commercial readiness gates
1. P23: authoritative meters, costs, plans/subscriptions, quota and billing sandbox.
2. P24–P29: monitoring, privacy, reconciled recovery, restore, security and measured capacity.
3. P30: exact candidate and full commercial/technical evidence; P31: immutable artifact; P32: authorized deployed release and smoke/rollback evidence.
4. Separate frontend and customer acceptance; provider-specific live connectivity and payment authorization; approved commercial terms, privacy, support, legal and operational controls.
5. Approved pilot results and owner authorization to sell. No marketing statement substitutes for proof. If any gate is missing, label the feature planned, contract-only, candidate or unavailable in that offer.
