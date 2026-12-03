# Future SaaS experience and brand

Planning only. No frontend implementation, screenshot or approved brand assets. ADR-0007 remains binding: backend contracts and certification precede customer frontend. Next.js is the expected stack, not an implemented app. This document adds design acceptance guidance, not an executable backend phase.

## Brand and presentation
Canonical brand: Nexus AI by DevOps Solutions IA (ADR-0001); technical prefix NXS. Present an enterprise, calm, premium and accessible interface: restrained neutral palette, legible typography, clear hierarchy, purposeful status colors, no decorative clutter or fictional operational statistics. Visual identity, domain, trademarks and exact components require owner approval. Do not describe NEXUS as a certified regulator, human replacement or unlimited autonomous service.

## Information architecture
| Surface | Intended users | Modules |
|---|---|---|
| Public website | Prospects | Home, solutions/use cases, platform, security/trust, plans or contact sales, docs, request demo, support and legal |
| Master Owner | Authorized platform administrators | Overview, organizations, plans, subscriptions, costs/usage, invoices/payments, discounts, partners, infrastructure, releases, alerts, audit, access management |
| Organization Owner | Tenant administrators | Overview, agent configuration, workflows, scheduling, campaigns, channels, integrations, customers, users/roles, budget/consumption, subscription, invoices, audit |
| Operator workspace | Tenant human operators | Assigned conversations, queue, permitted customer context, escalation, voice/messaging and task status |
| Partner / White Label | Authorized delegated partners | Scoped customer portfolio, branding, delegated onboarding, contracted subscriptions/prices, usage summaries, commissions/margins and support |
| Developer experience | Authorized developers | Versioned API docs, scoped credentials, integration configuration, sandbox examples and webhooks |

Master Owner is not a universal tenant-content reader; commercial administration and infrastructure/security rights are separate. Tenant and partner navigation must follow RBAC and commercial entitlements from backend contracts. Hiding a menu item never authorizes or prevents an API operation. Provider/model keys never reach browsers or model prompts.

## Core flows
Onboard organization -> assign versioned subscription -> configure approved capabilities -> connect sandbox channel -> validate agent/tool/workflow -> activate with required permission -> observe usage -> handle human handoff -> inspect audit -> reconcile invoice -> renew/change/offboard. Show actual receipt and reconciliation status; avoid displaying estimated usage as confirmed charges. Explain quota exhaustion and safe downgrade without data destruction. Use accessible loading/error/empty/permission states, predictable navigation, keyboard interaction, responsive layouts, clear data tables and export permissions. Display tenant context prominently; no shared browser cache or stale data on organization switch.

International views must expose only approved market/offer, locale, policy revision and channel eligibility from backend APIs; display consent/disclosure, privacy request and approval states where authorized. See [international strategy](international-market-strategy.md).

The Master Owner uses one shell with separate Business Control and Technical Control modules and a shared exception/approval inbox. Technical actions include costed infrastructure plans, node/Cell inventory, verification and rollback evidence, not a raw command terminal. Use backend authority for every operation. See [single-owner fleet operations](solo-owner-fleet-operations.md).

Master Owner includes an evidence-grounded AI assistant, subscriber support/feedback center, knowledge and learning revisions, automation controls, action receipts and decision inbox. The client support portal is tenant-scoped; no model or UI can confer authority. See [Owner AI and continuous learning](owner-ai-and-continuous-learning.md).

Expose Owner AI model/runtime identity, observed memory, queue, latency, quota, cost, evidence and disable controls. Free-only inference activation and model replacement follow [free-first inference](free-first-owner-ai-inference.md); no frontend action bypasses policy.

For the detailed Master Owner design and authority/module map, read [A08 architecture](../engineering/preparation/A08-master-owner-architecture.md) and [module contracts](../engineering/preparation/A08-module-contracts.json). Planning only.

Read [A11 API and interface contracts](../engineering/preparation/A11-interface-api-contracts.md), [existing source route inventory](../engineering/preparation/A11-existing-api-inventory.json) and [planned acceptance cases](../engineering/preparation/A11-acceptance-cases.json). Not implemented frontend or certified runtime.

## Frontend acceptance before launch
A separate governed frontend roadmap must map views and actions to stable versioned API contracts, test each role/tenant/partner boundary, sessions and revocation, accessible responsiveness, navigation, errors, concurrency-sensitive changes, payment sandbox and operator handoff. No customer dashboard should display fabricated uptime, revenue, provider connectivity or capability status. Use actual API values or explicit demo fixtures, and distinguish product preview, certified backend and live release. Include public website claims review, privacy/cookie decisions as applicable, service terms and support contact before publication.

Future checkout may expose approved USDT/USDC rail alongside bank/card, with fiat invoice, exact quote and network, fee disclosure and settlement status. No private keys or automated wallet debit. See [stablecoin strategy](stablecoin-settlement.md).
