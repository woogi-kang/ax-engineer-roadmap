# LLM Foundations

## Why it matters

LLMs generate outputs probabilistically. Input formats and model names do not define quality, cost, latency, freshness, or provenance. Model behavior must become explicit workflow limits and evaluation conditions.

## What to know

- Tokenization, input/output length, and prompt/KV-cache prefix stability
- Context windows, slot layout, and token budgeting
- Generation controls and nondeterminism
- Structured output (`strict` constrained decoding), post-hoc schema validation, and deterministic repair loops
- Model capability, latency (TTFT and TPOT), cost, and data-processing terms
- Prompting, retrieval, and fine-tuning roles
- Embeddings, BM25, Hybrid RAG (RRF), and pre-retrieval ACL and effective-date filters
- RAG retrieval and generation stages, grounding checks, and abstention
- Local, on-prem, and VPC serving sizing: quantization (FP16, Q8, Q4), VRAM/KV-cache math, and TCO
- Model-version change and regression risk

## How to decide

### Tokens and generation controls

A model reads and writes text in tokens. Price, context window, and output limits are all counted in tokens. The same sentence has a different token count on different models, so measure it from the usage in the response instead of estimating from characters.

An answer is built by scoring candidates for the next token and choosing one at a time. That is why the same input can give different answers. Lowering `temperature` concentrates choices on likely candidates, but even 0 does not guarantee the same answer ([Claude glossary](https://platform.claude.com/docs/en/about-claude/glossary), checked 2026-12-22). Some APIs do not accept this value at all ([API and SDK changes](./software-and-api.md#api-and-sdk-changes)). Do not rely on one setting for reproducibility: pin the model version, evaluate repeated runs on the same input, and validate against a schema.

### Rule, classification, retrieval, or generation

- Use deterministic rules for explicit conditions.
- Consider classification for defined categories.
- Evaluate retrieval first when existing facts are needed.
- Use generation for new language or recommendations.

Separate the stages so failures can be diagnosed independently.

### RAG versus source query

RAG can support policy and manual questions. Live order, inventory, and approval status should come from source systems. Do not treat a retrieval index as the source of truth.

### Prompting, retrieval, and fine-tuning

| Method | What it changes | Problem it fits | Example in the return workflow | Limit |
|---|---|---|---|---|
| Prompting | Instructions and examples in the request | The task or output format is ambiguous | Add "answer `human_review` for requests the policy does not cover" to the instructions | Facts the model does not know do not appear by rewording instructions |
| Retrieval (RAG) | Material placed in the request | The model lacks current policy or internal facts | Find the return-policy clause in force and include it | Material that retrieval misses is not reflected; input tokens grow with the material |
| Fine-tuning | The model itself (training changes the weights) | Format or tone varies even with instructions and examples | Train the support tone on reviewed answers | Needs retraining when policy changes and cannot show the source of an answer; personal data in training material must also be reviewed |

Measure a baseline with prompting first, then choose by the cause of the failed cases. When facts are missing, consider retrieval. When facts are right but format and tone vary, consider fine-tuning. They are not successive stages but answers to different problems, so they can be combined. Compare every change on the same evaluation set. [OpenAI accuracy guide](https://developers.openai.com/api/docs/guides/optimizing-llm-accuracy) (checked 2026-12-22).

### Context selection and compaction

Separate execution instructions, current task state, retrieved material, and long-term memory. Retain source, retrieval time, and access scope, and include what the next decision needs. When clearing old tool results or compacting a conversation, verify that approval scope, prohibited actions, unfinished work, and source references survive. This exercise applies the compaction and structured-note guidance in [Anthropic's engineering article](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (published 2025-09-29; checked 2026-10-26). It is not a concept introduced in the second half of 2026.

A compacted summary is not the live source of truth. Requery order, permission, and approval state before acting. Test whether memory correction and deletion reach retrieval results and later runs.

### A larger model

Fix missing data, ambiguous instruction, bad retrieval, or unclear acceptance before changing model size. Compare quality, cost, and latency on the same evaluation set.

### Context budgeting and prompt-cache layout

Concatenating long history naively raises both input-token cost and Time To First Token (TTFT). To maximize prompt/KV-cache hits, place immutable blocks at the prefix and append per-request dynamic data at the suffix.

| Order | Slot | Example budget (8k–16k window) | Cache stability | Operating rule |
|---|---|---:|---|---|
| 1 | System instructions + tool schemas | 800–1,500 tokens | Static (pinned) | Pin version; never inject per-request timestamps or random IDs in the prefix |
| 2 | Shared policies and domain glossary | 1,000–2,500 tokens | Semi-static | Refresh only on policy revision; track prompt-cache hit rate |
| 3 | Retrieved evidence chunks (with provenance and effective date) | 1,500–4,000 tokens | Dynamic | Cap top-k; truncate from lowest rank when over budget |
| 4 | Current task state + recent turns | 500–2,000 tokens | Dynamic | Exclude approval scope, prohibited actions, and open IDs from compaction |
| 5 | Output + reasoning reserve | 800–2,000 tokens | Reserved | Set explicit `max_output_tokens`; route truncation to hold or retry |

Each provider has a minimum cacheable length. On the Claude API it is 512, 1,024, 2,048, or 4,096 tokens depending on the model; on OpenAI it is 1,024 tokens for GPT-5.6 and later. A shorter prefix is processed without an error and simply is not cached. If slot 1 is 800 tokens and only that part is marked for caching, the cost does not change on models whose minimum is 1,024 tokens or more. Check whether slots 1 and 2 together pass the minimum of the model in use, and confirm with the cache token counts in the response. On the Claude API, nothing was cached if `cache_creation_input_tokens` and `cache_read_input_tokens` are both 0. [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) (checked 2026-12-22).

### Structured output and deterministic validation loop

Contract every machine-consumed output with a JSON Schema rather than free-form prose. When a provider supports `strict` constrained decoding, grammar enforcement can reduce syntax errors during sampling, **but schema compliance alone never proves factual accuracy or source grounding.** Pair schema checks with deterministic evidence verification and a bounded repair loop (at most 1–2 retries before falling back to human review).

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ax-desk-triage-v1",
  "type": "object",
  "additionalProperties": false,
  "required": ["predicted_label", "evidence_quote", "policy_id", "confidence"],
  "properties": {
    "predicted_label": { "type": "string", "enum": ["auto_guide", "human_review"] },
    "evidence_quote": { "type": "string", "minLength": 5, "maxLength": 240 },
    "policy_id": { "type": "string", "pattern": "^POL-[0-9]{3}$" },
    "confidence": { "type": "number", "minimum": 0.0, "maximum": 1.0 }
  }
}
```

- **Check provider limits before sending**: The schema above is our own validation contract, and a provider may reject it as is. Structured outputs on the Claude API return `400` when `minimum` or `maximum` is present, and accept `minLength` and `maxLength` without enforcing them. OpenAI structured outputs support these keywords. Remove keywords the provider rejects before sending, then validate the answer in code against the full original schema. Support also differs by model, so check again when changing models. [Claude schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules), [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) (checked 2026-12-22). The table in the [LLM engineering lesson](https://axroadmap.com/ax/models/) (Korean) compares where each provider takes the schema.
- **Constrained decoding (`strict: true`)**: Prefer it because it greatly reduces missing keys, wrong types, and out-of-enum values that would break downstream parsers. An answer that ends in a refusal or hits the output limit may not match the schema. Check the stop reason first and handle such answers separately.
- **Post-hoc validation + deterministic repair**: Verify in code that `evidence_quote` appears verbatim in the input or retrieved source. If grounding fails or JSON parsing fails after bounded retries, downgrade safely to `human_review` and record `fallback_reason`.

### Hybrid RAG with pre-retrieval ACL and effective-date filters

Pure vector search misses clause numbers, SKU codes, and exact identifiers in internal policies and contracts. Combine lexical search (BM25) and dense vector search with Reciprocal Rank Fusion (`score = Σ 1 / (k + rank)`, typically `k = 60`), and **always enforce user ACL and `is_latest` / effective-date filters before scoring (pre-retrieval).**

```mermaid
flowchart LR
    Q["User query + role + as_of date"] --> F["Pre-retrieval filter<br/>ACL role · is_latest=1 · effective date"]
    F --> B["BM25 lexical search"]
    F --> V["Dense vector search"]
    B --> R["RRF fusion and rerank"]
    V --> R
    R --> G{"Evidence sufficiency<br/>(score threshold and conflict check)"}
    G -->|"Sufficient"| GEN["Generate cited draft with effective date"]
    G -->|"Missing or conflicting"| ABS["Abstain or hand off to human"]
```

### Local, on-prem, and VPC LLM serving sizing

When network separation, privacy controls, or high steady traffic motivate self-hosted serving (vLLM, SGLang, Ollama), size capacity quantitatively across **VRAM budget, concurrency-scaled KV cache, TTFT/TPOT SLAs, and Build-vs-Buy TCO**:

```text
Model weights VRAM (GB) ≈ params_B × (quant_bits / 8) × 1.10 (engine overhead)
KV cache VRAM (GB)      = (2 × num_layers × num_kv_heads × head_dim × seq_len × concurrency × kv_bytes) / 10^9
Total VRAM (GB)         = model weights + KV cache + activation headroom (~1.5 GB)
```

Illustrative sizing for an 8B GQA model (32 layers, 8 KV heads, `head_dim = 128`, FP16 KV 2 bytes, `seq_len = 4,096`) on a single 24 GB GPU (illustrative estimate; benchmark exact engine paging and batching overhead before provisioning):

| Configuration | Weight VRAM | KV cache @ conc. 8 | KV cache @ conc. 32 | Total required (conc. 8 / 32) | 24 GB GPU verdict |
|---|---:|---:|---:|---:|---|
| 8B · FP16 (16-bit) | ~17.6 GB | ~4.3 GB | ~17.2 GB | 23.4 GB / 36.3 GB | Tight @ 8 / OOM @ 32 |
| 8B · Q4 (4-bit) | ~4.4 GB | ~4.3 GB | ~17.2 GB | 10.2 GB / 23.1 GB | Fit @ 8 / Tight @ 32 |

- **TTFT (Time To First Token)**: Prefill phase, largely compute-bound (TFLOPS). Interactive assistance typically targets `p95 TTFT <= 1.5s`.
- **TPOT (Time Per Output Token)**: Decode phase, largely memory-bandwidth-bound (GB/s). Comfortable streaming typically targets `TPOT <= 50 ms/token` (≥ 20 tokens/s per user).
- **Build vs Buy (TCO)**: Dedicated GPUs and operations labor create high fixed monthly cost. Below break-even daily request volume, commercial APIs are usually cheaper when data policy permits; above break-even or under strict non-egress rules, validate quantized quality and concurrency before committing to self-hosting.

## Practice

1. Collect normal, edge, and failed inputs.
2. Compare a deterministic baseline with an LLM approach.
3. Evaluate retrieval and generation separately.
4. Define refusal and handoff for missing or conflicting sources.
5. Regression-test model, prompt, and context changes.
6. Test token, latency, and cost limits.
7. Run the same request before and after compaction and check preservation of approval scope, prohibited actions, and unfinished work.
8. Verify input format, tool calls, and error handling against the same criteria when the API or SDK changes.
9. Calculate VRAM, TTFT/TPOT, and monthly TCO across FP16/Q4 quantization, sequence lengths, and concurrency levels for 8B–70B serving scenarios.

Runnable repository code labs:
- Structured output, source-grounding verification, and Golden/Holdout gates: [`labs/04-llm-engineering-eval/`](../../labs/04-llm-engineering-eval/README.md)
- VRAM and KV-cache capacity sizing, TTFT/TPOT SLA estimation, and Build-vs-Buy TCO: [`labs/05-local-llm-serving/`](../../labs/05-local-llm-serving/README.md)
- BM25 + Vector + RRF hybrid search, pre-retrieval ACL and effective-date filters, and abstention: [`labs/06-enterprise-rag/`](../../labs/06-enterprise-rag/README.md)

## Evidence

- Model-selection decision, serving mode (API vs VPC/local), and VRAM/TCO sizing sheet
- Model, prompt, retrieval, and JSON Schema versions plus prompt-cache hit rate
- Evaluation set and results separated by retrieval and generation stages
- Token and latency (TTFT/TPOT) measurements and [total cost per accepted completed workflow](production-operations.md#total-cost-per-completed-workflow)
- Context-selection, budgeting, compaction, deletion policy, and constraint-preservation tests
- Pre-retrieval ACL and effective-date filters plus source, refusal, and handoff rules
- Change approval and regression record

## Failure patterns

- Filling the whole context window because it is available
- Hiding retrieval provenance, freshness, and missingness
- Confirming quality from a few good examples
- Treating fluency as factual and workflow correctness
- Comparing model prices while ignoring integration, evaluation, and correction cost

## Collaborators

- Workflow owner: acceptable results and refusal
- Data owner: source, copy, and freshness
- Security and privacy: input, retention, and vendor terms
- Operations: cost, latency, and incident limits

## Sources

- [`PRIMARY_OFFICIAL` Anthropic, Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (published 2025-09-29; rechecked 2026-12-17)
- [`PRIMARY_OFFICIAL` Claude API, Glossary](https://platform.claude.com/docs/en/about-claude/glossary) · [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [Structured outputs, Schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` OpenAI API, Optimizing LLM accuracy](https://developers.openai.com/api/docs/guides/optimizing-llm-accuracy) · [Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) · [Structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` roadmap.sh, AI Agents Roadmap](https://roadmap.sh/ai-agents) (rechecked 2026-12-17)
- [`PRIMARY_REPOSITORY` AI Agents content](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
