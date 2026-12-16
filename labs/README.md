# AX Desk Labs — Production AX Engineering Code Labs (`v0.1` → `v1.0`)

[English](README.md) · [한국어](README.ko.md) · [Roadmap Home](../README.md)

This directory is the **Tier 2 (Engineering Track)** codebase for the AX Engineer Roadmap.
Instead of isolated toy scripts, you build one commerce operations platform — **AX Desk** — across 10 progressive stages from `v0.1` to `v1.0`, verifying design, evaluation, security, and production-operations controls with automated tests.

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
| 02 | `v0.2` | [`02-process-redesign/`](./02-process-redesign/) | 8 tests | Explicit ticket state machine (blocks illegal transitions & enforces approval boundaries), AS-IS/TO-BE bottleneck analyzer |
| 03 | `v0.3` | [`03-reliable-automation/`](./03-reliable-automation/) | 8 tests | SQLite idempotent settlement pipeline, cutoff-delay hold, conflicting duplicate DLQ isolation, source-of-truth reconciliation |
| 04 | `v0.4` | [`04-llm-engineering-eval/`](./04-llm-engineering-eval/) | 8 tests | Structured output, source-grounding verification, 3-mode provider (`mock`/`ollama`/`api`), Golden/Holdout Release Gate |
| 05 | `v0.5` | [`05-local-llm-serving/`](./05-local-llm-serving/) | 8 tests | VRAM & KV-cache capacity sizing, concurrency TTFT/TPOT SLA estimator, Build-vs-Buy TCO model |
| 06 | `v0.6` | [`06-enterprise-rag/`](./06-enterprise-rag/) | 8 tests | 18-policy Hybrid Search (BM25 + Vector + RRF), pre-retrieval ACL & effective-date filters, grounded abstention |
| 07 | `v0.7` | [`07-agents-and-mcp/`](./07-agents-and-mcp/) | 8 tests | JSON-RPC 2.0 read-only MCP server, Tool Guard (allowlist, loop detection, step/cost budgets), human handoff |
| 08 | `v0.8` | [`08-hitl-workflows/`](./08-hitl-workflows/) | 8 tests | SQLite Durable HITL engine, idempotency-key (`K1→B-71`) recovery, approval queue, optimistic versioning, compensating transactions |
| 09 | `v0.9` | [`09-enterprise-security/`](./09-enterprise-security/) | 8 tests | AI Gateway: 5-type Korean PII redaction, prompt-injection blocking, dual-egress boundary, RBAC cache isolation, audit logging |
| 10 | `v1.0` | [`10-llmops-operations/`](./10-llmops-operations/) | 8 tests | OTel-compatible tracing, explicit-denominator SLI/SLO, canary comparison, circuit breaker, automatic rollback & incident memo |

## Quickstart (Runs in Under 1 Minute — No API Keys or GPU Required)

All 10 labs run with **Python 3.11+ standard library and `pytest` only** (zero third-party runtime dependencies). Labs involving LLM calls default to deterministic `mock` mode so all **80 tests** run offline.

```bash
cd labs

# 1) Verify all 10 reference solutions at once (80 tests)
pytest

# 2) Implement a lab yourself (starter mode: fill in TODOs to turn tests green)
AX_LAB_TARGET=starter pytest 04-llm-engineering-eval/tests

# 3) Run Lab 04 evaluation against local Ollama or a commercial API
AX_PROVIDER=ollama AX_MODEL=qwen2.5:7b python3 04-llm-engineering-eval/solution/run_eval.py
```

## License

All code and tests in `labs/` are released under the [MIT License](../LICENSE).
