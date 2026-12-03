# Component boundaries — historical P00 baseline

The following paragraph preserves the original P00 planning snapshot; it is not the current implementation inventory. For current phase/requirement ownership, see the [product capability catalog](../product/capability-catalog.json), [SaaS operating model](../product/saas-operating-model.md) and canonical NXS registry. No deployment claim follows from component existence.

# Planned Component Boundaries

The backend app and shared packages will host HTTP/control-plane capabilities. Media gateway, workers, Sentinel and node agent are independently deployable planned services. Infrastructure reserves local, cell, Nomad, Asterisk, Kamailio and production boundaries. Except for `apps/backend` mapping to the minimal ASGI runtime, these are **PLANNED / NOT IMPLEMENTED** in P00.
