# AX Desk Labs — Production AX Engineering Code Labs (`v0.1` → `v1.0`)

[English](README.md) · [한국어](README.ko.md) · [Roadmap Home](../README.md)

This directory is the **Tier 2 (Engineering Track)** codebase for the AX Engineer Roadmap.
The 10 labs share the **AX Desk** commerce operations domain and a progressive `v0.1` → `v1.0` design, implemented as **self-contained, zero-dependency Python modules** rather than a monolithic cross-imported application so you can study, implement, and test each stage independently.

- **Live LLM provider support**: Lab 04 (`04-llm-engineering-eval/`) connects to live providers via [`shared/providers.py`](./shared/providers.py) (`mock` by default, plus `ollama`, `openai`, `anthropic`, and `gemini` over Python stdlib `urllib.request`). All other labs are deterministic offline modules requiring no API keys or GPU.
- **Default Anthropic model**: Without `AX_MODEL`, the provider calls `claude-sonnet-5-6` (checked against the official docs on 2026-12-22). This model rejects `temperature` and forced `tool_choice`, so a reply can arrive without a tool call. Lab 04 validates the text of such a reply against the same schema and routes it to `검토` (human review) if it fails. The automated tests use mocked replies only and never call the live API.
- **MCP harness scope**: Lab 07 (`07-agents-and-mcp/`) implements an in-process JSON-RPC 2.0 teaching server and Tool Guard harness rather than a network/stdio transport daemon. It mimics only `tools/list`, `tools/call`, and the `content` and `structuredContent` response shape from the MCP specification, and omits request `_meta` checks, the response `resultType`, and `server/discover`. The [lab README](./07-agents-and-mcp/README.md) lists the differences (in Korean).

## 2-Tier Learning Structure

Every module shares the same workflow problem and architecture, branching by role:

| Track | Audience | How you learn | Completion criteria |
| :--- | :--- | :--- | :--- |
| **Tier 1 · Practitioner** | PMs, domain owners, operations staff, non-developers | Diagrams, trade-off tables, browser simulators, and decision worksheets on [axroadmap.com/ax/](https://axroadmap.com/ax/) | Define automation boundaries, evaluation rules, security, and rollback decisions with zero local setup |
| **Tier 2 · Engineering** | Junior/senior backend, full-stack, data, and AI engineers | Implement `starter/` in `labs/XX-...` → pass `pytest` and Eval Gates | Pass functional, failure, and security test suites plus quantitative release gates |

## AX Desk Evolution Roadmap (`v0.1` → `v1.0`)

| Lab | Version | Directory | Tests | Core Engineering Deliverables |
| :--- | :--- | :--- | :--- | :--- |
| 01 | `v0.1` | [`01-discovery/`](./01-discovery/) | 8 tests | 60-ticket profiling, rule baseline, ROI/break-even calculator, Execution Contract validation |
| 02 | `v0.2` | [`02-process-redesign/`](./02-process-redesign/) | 24 tests | Explicit ticket state machine (blocks illegal transitions, auto-guiding of tickets that are not low risk, and approvals by actors not on the approver list), AS-IS/TO-BE bottleneck analyzer (with approver active time) |
| 03 | `v0.3` | [`03-reliable-automation/`](./03-reliable-automation/) | 9 tests | SQLite atomic (`BEGIN IMMEDIATE`) idempotent settlement pipeline, cutoff-delay hold, conflicting duplicate DLQ isolation, source-of-truth reconciliation |
| 04 | `v0.4` | [`04-llm-engineering-eval/`](./04-llm-engineering-eval/) | 9 tests | Structured output, source-grounding verification, live/offline provider layer (`mock`/`ollama`/`openai`/`anthropic`/`gemini`), Golden/Holdout Release Gate |
| 05 | `v0.5` | [`05-local-llm-serving/`](./05-local-llm-serving/) | 9 tests | VRAM & KV-cache capacity sizing, concurrency TTFT/TPOT SLA estimator, Build-vs-Buy TCO model |
| 06 | `v0.6` | [`06-enterprise-rag/`](./06-enterprise-rag/) | 10 tests | 18-policy Hybrid Search (BM25 + sparse TF-IDF cosine + RRF), pre-retrieval ACL & effective-date filters, conflict-aware grounded abstention |
| 07 | `v0.7` | [`07-agents-and-mcp/`](./07-agents-and-mcp/) | 9 tests | In-process MCP-style JSON-RPC 2.0 read-only harness (teaching subset), Tool Guard (allowlist, loop detection, step/cost budgets), human handoff |
| 08 | `v0.8` | [`08-hitl-workflows/`](./08-hitl-workflows/) | 11 tests | SQLite Durable HITL engine, idempotency-key (`K1→B-71`) & crash recovery (`IN_PROGRESS` reconciliation), approval queue, optimistic versioning, compensating transactions |
| 09 | `v0.9` | [`09-enterprise-security/`](./09-enterprise-security/) | 14 tests | AI Gateway: 5-type Korean PII redaction (incl. foreign RRN), prompt-injection blocking, URL-parsed dual-egress boundary, RBAC cache isolation, audit logging |
| 10 | `v1.0` | [`10-llmops-operations/`](./10-llmops-operations/) | 13 tests | OTLP/JSON tracing (`resourceSpans`), explicit-denominator SLI/SLO, canary comparison, circuit breaker, automatic rollback & incident memo |

## Quickstart (Runs in Under 1 Minute — No API Keys or GPU Required)

All 10 labs run with **Python 3.11+ standard library and `pytest` only** (zero third-party runtime dependencies). Lab 04 defaults to deterministic `mock` mode (with optional `ollama`, `openai`, `anthropic`, and `gemini` providers in `shared/providers.py`), so all **116 tests** run offline.

```bash
cd labs

# 1) Verify all 10 reference solutions at once (116 tests)
pytest

# 2) Implement a lab yourself (starter mode: fill in TODOs to turn tests green)
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests

# 3) Run Lab 04 evaluation against local Ollama or a commercial API (openai/anthropic/gemini)
AX_PROVIDER=ollama AX_MODEL=qwen3:4b-instruct-2507-q4_K_M python3 04-llm-engineering-eval/solution/run_eval.py
```

These commands are written for macOS/Linux shells and Git Bash on Windows. On Windows, use `python` instead of `python3`. PowerShell has no `NAME=value command` syntax, so set the environment variable first and remove it when you are done; otherwise the next `pytest` in the same window also runs against starter. The same applies to the `AX_LAB_TARGET=starter` command in every lab (checked against the official docs on 2026-12-22, not run on Windows).

```powershell
$env:AX_LAB_TARGET = "starter"
pytest 04-llm-engineering-eval/tests
Remove-Item Env:AX_LAB_TARGET
```

If every ticket falls back on a commercial API, check the `폴백 이유` (fallback reasons) list under the table first. If it shows `CERTIFICATE_VERIFY_FAILED` on macOS with Python from python.org, run `/Applications/Python 3.x/Install Certificates.command` once, or put `SSL_CERT_FILE=/etc/ssl/cert.pem` before the command.

## License

All code and tests in `labs/` are released under the [MIT License](../LICENSE).
