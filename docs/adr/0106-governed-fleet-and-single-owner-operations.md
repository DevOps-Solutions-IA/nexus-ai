# ADR-0106: Governed fleet expansion and single-owner operations

Status: proposed future implementation contract, product owner authorized planning scope on 2026-12-02. No runtime, cloud subscription, new production node, price or market is activated here.

## Context and authority
P05 provisions Organizations, not servers. P18 registers logical Cells, assigns Organizations and supports same-Cell suspend/resume. ADR-0099 forbids live relocation and automatic cross-Cell reassignment. P20 Sentinel observes, diagnoses and proposes only bounded registered actions. ADR-0101 forbids direct arbitrary cloud, shell, SSH, deployment or destructive authority. Preserve all certified boundaries.

## Decision
Distinguish three independent lifecycle objects: NEXUS infrastructure nodes and shared services; logical Cells and their certified workload capacity; tenant Organizations and durable placement. A node is physical/virtual compute, a Cell is a logical execution boundary, and an Organization is the tenant. No one-to-one mapping is implied. Shared services and control/data planes can require scaling independently of customer count and Cell count. Keep PostgreSQL authoritative; no implicit sharding, failover or tenant movement.

The future Master Owner control center presents one commercial/technical experience, not a new superuser. Reuse existing domain authorities and add scoped fleet APIs and a dedicated provisioner with registered typed provider adapters and least-privilege credentials. Sentinel may recommend a versioned plan but must not execute cloud or arbitrary commands directly. A deterministic workflow binds desired/observed inventory, costed plan, target, policy, release, approval fingerprint and expiry; reserves quotas and capacity, reconciles provider receipts, verifies identity/health/security, and only then admits new capacity. Unknown outcomes quarantine and reconcile; never blind retry or delete. An approved free-tier budget is not permission to exceed provider terms, evade quotas or incur expenses. Free-only by default; explicit owner authorization before paid resources or material production changes. Low-risk automatic actions require named, separately certified policy and bounded spend and concurrency.

Initial infrastructure requires separately authorized bootstrap outside the dashboard, and independently recoverable management access. The dashboard cannot be the only way to recover its own failed control plane. All later production expansion remains subject to P31 immutable artifacts, P32 governed deployment, security and verified capacity. Backend APIs are certified by P30 using synthetic/lab evidence; customer-facing and owner UI follows backend certification under ADR-0007. No changes to READY phases or claim of production readiness.

## Single-owner operating model
Routine customer self-service, invoices, alerts, backup schedules and certified workflows minimize manual effort. A consolidated exception/approval queue exposes owner decisions. Separate operational identities, step-up authentication and audit remain mandatory even when one person fills multiple roles. No fictitious independent reviewer; obtain qualified external review when required. Maintain tested recovery kit, owner-absence safe mode, explicit support hours and escalation boundaries. Not a promise of zero work, zero costs or 24/7 human response.

## Implementation
NXS-FLEET-001..012 allocate mandatory future scope P23–P32. See [single-owner fleet operations](../product/solo-owner-fleet-operations.md). Existing requirements and ADRs remain binding; this planning ADR does not supersede P18 or P20 restrictions.
