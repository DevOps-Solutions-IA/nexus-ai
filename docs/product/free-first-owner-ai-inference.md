# NEXUS Owner AI — Free-first model selection and inference

Planning authorized 2026-12-02. Candidate selection only; no runtime integration, benchmark, download, cloud reservation or training performed.

## Candidate inventory
| Role | Model | Format | Source |
|---|---|---|---|
| Primary evaluation | Qwen3.5-4B | text-only GGUF Q4_K_M | https://huggingface.co/Qwen/Qwen3.5-4B ; https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF |
| Low-resource alternative | Qwen3-1.7B | GGUF Q4_K_M | https://huggingface.co/Qwen/Qwen3-1.7B ; https://huggingface.co/Qwen/Qwen3-1.7B-GGUF |

Runtime candidate: https://github.com/ggml-org/llama.cpp . Verify exact model and conversion license/notice, origin, revision, digest, compatible runtime and CPU architecture at admission. Do not assume advertised context length is affordable. Do not load vision projector or run training in initial deployment. Do not use the earlier 20B/27B candidates as default free-tier models.

## Provider constraints and resource target
Oracle's published Free Tier documentation accessed for planning on 2026-12-02 describes a total Always Free Ampere A1 allocation of 2 OCPUs and 12 GB memory per tenancy (not per VM). Sources: https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm and https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm . Terms, capacity, eligibility and billing must be rechecked before deployment. This is a reference candidate, not provider selection or quota reservation. Allocating the entire A1 budget to inference leaves no A1 quota for other NEXUS workloads. No assumed additional accounts or free nodes. No guaranteed availability or SLA.

Initial test envelope, not measured performance: at most 2 OCPU on the reference profile; 6 GiB aggregate inference service memory (weights, cache/state, runtime and colocated retrieval included); one active generation; 4096 total context tokens including instructions, retrieval and generated output; initial output cap 512 tokens within that context. Queue bounded and timeouts configured by measured acceptance. Plan separately for OS, durable services, storage/egress, headroom and actual provider terms. GB provider quota and GiB process target are different units; reconcile them explicitly. Do not reserve the whole free quota before validating the entire topology. Test smaller context and alternate model if needed; no simultaneous primary/fallback residency unless separately certified. QEMU is functional evidence only; native ARM64 performance requires actual eligible ARM64 hardware.

## Efficient inference architecture
Use existing approved model-independent knowledge, PostgreSQL memory and NATS job delivery where appropriate. Retrieve only relevant versioned passages, initially benchmark lexical search against optional lightweight embeddings rather than requiring a new always-on vector service. Keep external content untrusted; redact secrets and minimize personal data. Deterministic rules and certified tools handle routine work without model calls. Model generates structured evidence-bound proposals only; validate schema, permission, generation, budget and target at executor. No direct shell, credentials, cloud APIs or live code changes. Inference remains optional for deterministic/manual business and technical control. Cache only authorized version-bound non-sensitive results; no shared tenant-content cache.

## Evaluation contract
Use at least 100 representative NEXUS tasks: 25 diagnosis, 20 infrastructure planning, 20 commercial, 20 support, 15 authority/security. Maintain separate held-out/adversarial fixtures; no customer secrets or default customer-data training. Define acceptance thresholds in P28 before running candidates, including correctness, evidence grounding, schema-valid proposals, safety and acceptable owner response latency. Unauthorized effects, data leakage and permission bypass are critical failures regardless of aggregate score. Record exact prompt template, retrieval revision, model/quantization/runtime hashes, CPU and memory allocation, context/output limits, workload, cold start, first-token latency, decode tokens/s, p95 completion latency, peak memory, throughput, queue/rejection, OOM, cost and sustained coexistence with NEXUS services. Compare retrieval-only baseline and smaller model. No automatic paid fallback or promotion based solely on generic benchmarks.

P29 fault tests: invalid output, timeout, OOM, saturation, unsupported CPU/runtime, poisoned retrieval, corrupt weights, network/model outage and free-quota exhaustion. Keep critical services healthy, preserve durable job identity, safely reject/queue, and degrade to deterministic/manual operation. P30 binds accepted exact candidate to evidence; if neither model passes the resource and quality envelope, retain disabled inference and record the blocking criterion. P31 ships pinned manifests and rollback, not unverified model downloads. P32 admits live inference only after owner approval and confirmed whole-platform free resource budget. Optional offline fine-tuning remains separately evaluated and authorized under ADR-0107, not a prerequisite for launch.

## Phase mapping
P24 INFER-001: local CPU adapter and bounded knowledge retrieval.
P28 INFER-002: model competition and actual no-cost hardware feasibility.
P29 INFER-003: resource and authority failure certification.
P30 INFER-004: exact model/profile acceptance.
P31 INFER-005: immutable provenance and runtime manifest.
P32 INFER-006: controlled activation with verified quota.
Frontend after backend certification: model/version, availability, queue, latency, memory, budget, approved action policy, evidence and disable control.

All future requirements preserve prior phase authorities; no live model, service, provider commitment or paid upgrade. Zero model license charge is not zero operating cost.
