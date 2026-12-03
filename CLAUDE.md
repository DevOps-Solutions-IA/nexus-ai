# Claude Code entrypoint

Claude Code uses the universal [AGENTS.md](AGENTS.md) protocol. `.nxs/project-state.json`, Git, and GitHub are authoritative. Do not create agent-specific state, infer status from chat, or bypass `make nxs-preflight PHASE=<phase>`.

Mandatory continuation: read [permanent handoff](docs/engineering/agent-continuity.md) and [phase plans](docs/engineering/phase-plans/README.md), then follow AGENTS.md and canonical NXS state. Never skip a phase or infer GO from a planning PR.
