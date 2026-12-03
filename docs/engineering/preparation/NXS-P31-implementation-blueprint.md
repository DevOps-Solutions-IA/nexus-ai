# NXS-P31 — detailed pre-admission design

DESIGN ONLY. No implementation, admission, runtime change, or certification. Revalidate this baseline against the actual predecessor closure. Canonical requirements and existing domain authorities prevail.

## Implementation contracts

Build immutable release from approved P30 identity only. Manifest links source commit, image platform digests, toolchain, lockfile, migrations, schema compatibility, SBOM/provenance, signature/checksum, operator docs, rollback and evidence. Pin infrastructure templates and provider adapters without live credentials. Include versioned API contracts, market/provider approval checklist, ledger compatibility and support policy. Knowledge/model package includes approved source/eval manifest, exact model/runtime/quantization hashes and license notices; no weights in Git or unapproved runtime downloads. Separate release publication authorization from deployment.

## Existing authority inventory

- [src/nexus_ai/core/config.py](../../../src/nexus_ai/core/config.py)
- [src/nexus_ai/core/health.py](../../../src/nexus_ai/core/health.py)
- [src/nexus_ai/domain/registry.py](../../../src/nexus_ai/domain/registry.py)
- [src/nexus_ai/cells/service.py](../../../src/nexus_ai/cells/service.py)
- [src/nexus_ai/domain/auth/rbac.py](../../../src/nexus_ai/domain/auth/rbac.py)

## Dependency-ordered implementation packages

### 1. NXS-RELEASE-001 — Reproducible immutable backend release

Dependencies: NXS-CERT-001, NXS-CERT-002.

Release a reproducible immutable artifact bound to certified P30 implementation, provenance, checksums, pinned artifacts and rollback documentation under explicit authorization.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 2. NXS-COM-015 — Commercial release and operator documentation

Dependencies: NXS-COM-014, NXS-RELEASE-001.

Include versioned API contracts, migrations, configuration schemas, operator guides, sandbox onboarding, reconciliation and rollback runbooks in immutable release. Preserve historical price and ledger semantics across upgrades; no embedded credentials or fictitious production plans.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 3. NXS-MKT-011 — Market onboarding and commercial release package

Dependencies: NXS-MKT-010, NXS-COM-015.

Publish versioned market configuration schemas, legal-review checklist, provider and data-flow inventory, pricing and support templates, localization/contract API contracts and enablement/rollback runbooks. No executable legal rule defaults, unsupported prices or live credentials in release.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 4. NXS-FLEET-011 — Immutable infrastructure templates and operator package

Dependencies: NXS-FLEET-010, NXS-COM-015, NXS-MKT-011.

Publish versioned declarative infrastructure plans, reviewed provider adapters, configuration/secret-reference schema, node bootstrap and attestation, release/rollback and backup runbooks, operational API contracts and owner recovery playbook. Choose tooling after technical review; no infrastructure credentials, live deployment or unapproved provider in artifacts.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 5. NXS-PAY-010 — Payment procurement and release package

Dependencies: NXS-PAY-009, NXS-MKT-011.

Publish approved adapter contracts and sandbox runbook, pricing revision and settlement reconciliation procedures, fee/contract review checklist and provider exit plan; no secrets or live configuration. Include stablecoin quote/receipt, treasury and incident/issuer-freeze runbooks with no live secrets.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 6. NXS-OPS-012 — Versioned operational knowledge and automation release package

Dependencies: NXS-OPS-011, NXS-FLEET-011.

Publish reviewed knowledge revisions, typed action catalog, policy schema, customer communication templates, escalation/recovery playbooks and API contracts with versioned release and rollback. No secrets, real customer data, executable prompt instructions or unapproved action activation. Engineering change proposals follow canonical release and review gates.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 7. NXS-LEARN-008 — Versioned knowledge and optional model artifacts

Dependencies: NXS-LEARN-007, NXS-OPS-012.

Publish approved knowledge/eval manifest, release compatibility, model or adapter identity where applicable, training lineage, promotion and rollback runbook, known limits and cost policy. No raw customer data, secrets, or unapproved models in release.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

### 8. NXS-INFER-005 — Pinned model and local runtime supply-chain package

Dependencies: NXS-INFER-004, NXS-LEARN-008.

Publish versioned model/runtime manifest with upstream revisions, license/notices, hashes, GGUF provenance, compatible CPU architecture/build, prompt template, context and budget configuration, benchmark evidence, offline recovery and rollback. No weights committed to Git, no unverified remote code, floating production tag, secrets, customer data or automatic third-party downloads at runtime. Verify supply-chain and vulnerability policy before admission.

At admission map this requirement to specific code, schema/API where applicable, permission, state/effect invariant, positive/negative/failure tests and evidence. Do not mark validated from this document.

## Phase acceptance matrix

Rebuild/verify artifact identity per release policy, rehearse install/upgrade/rollback with preserved ledger and knowledge, validate licenses, signatures, config schema and absent secrets. Reject mutable tags, mismatched digests, incompatible migration or unapproved model.

Owned deferred obligations: none currently registered. Verify latest authority before execution.

## Exit

All 8 mandatory requirements must be implemented and validated; 31 canonical gates, independent review where required, exact-head CI and official two-commit closure. No next phase without READY/GO. Preserve failed evidence.
