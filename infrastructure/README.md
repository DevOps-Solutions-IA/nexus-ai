# Infrastructure

Local dependencies are implemented in `compose.yaml`. Canonical main through P18
includes the P11 application-level Asterisk/ARI contract and P18 PostgreSQL-authoritative
Cell placement/admission foundation. These are not production infrastructure deployments.

Production Asterisk infrastructure is not deployed. P19 is BUILDING/PENDING on
`feat/nxs-p19-sip-scaling`. Its reference configuration and disposable Kamailio/Asterisk
protocol fixtures now exist under `infrastructure/kamailio/`; these are implementation
branch artifacts, not production infrastructure or canonical-main P19 capability.
Local executable proofs and historical attempts are distinguished under
`.nxs/evidence/NXS-P19/`; independent audit and closure remain separate gates.
Nomad and fleet orchestration are later scope. Production infrastructure
and deployment remain P32; no capacity or failover certification is implied.

See `docs/adr/0100-sip-edge-routing-authority.md` and
`docs/engineering/nxs-p19-sip-edge-scaling-design.md` for the P19 contract.
The [SaaS operating model](../docs/product/saas-operating-model.md) classifies logical infrastructure, tenant boundaries, provider obligations, cost and commercial readiness gates. Physical sizing and production topology remain subject to measured evidence.

Planned commercial operational controls (P24-P32), including telemetry, recovery, capacity and deployment verification: [commercial roadmap](../docs/engineering/commercial-control-plane-roadmap.md). No commercial readiness or provider activation is implied.

Market-specific provider/data-route eligibility, recovery, capacity and controlled activation are planned in [international strategy](../docs/product/international-market-strategy.md); no geographic residency or live provider claim.

Future fleet lifecycle, initial bootstrap, shared-service capacity and Cell expansion are governed by [fleet roadmap](../docs/product/solo-owner-fleet-operations.md) and ADR-0106. No live provider or automatic failover claim.

<!-- NXS:DOC_STATUS_START -->
> Generado desde `.nxs/phase-registry.json` y `.nxs/project-state.json`. **Representa el estado de esta revisión**, no necesariamente de `main` cuando se consulta una PR. No acredita merge ni certificación externa.

**Fases READY/GO:** 22 de 33. **Próxima fase permitida:** `NXS-P22` (`ACTIVE_PHASE_ONLY`).

| Área | Fase | Estado |
|---|---|---|
| Telefonía/ARI | `NXS-P11` | `READY / GO` |
| Placement | `NXS-P18` | `READY / GO` |
| SIP/Kamailio | `NXS-P19` | `READY / GO` |
| Sentinel | `NXS-P20` | `READY / GO` |
| Compliance | `NXS-P21` | `READY / GO` |
| Auditoría | `NXS-P22` | `BUILDING / PENDING` |
| Capacidad | `NXS-P28` | `PLANNED / PENDING` |
| Failover | `NXS-P29` | `PLANNED / PENDING` |
| Certificación backend | `NXS-P30` | `PLANNED / PENDING` |
| Release | `NXS-P31` | `PLANNED / PENDING` |
| Despliegue | `NXS-P32` | `PLANNED / PENDING` |

Los fixtures y configuraciones de referencia **no constituyen infraestructura de producción desplegada**. La autorización humana, el artefacto verificable y las evidencias operativas son requisitos separados.
<!-- NXS:DOC_STATUS_END -->
