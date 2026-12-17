# Eight-Stage AX Workflow Transformation

## Purpose

This sequence moves one workflow from selection and redesign into operations and reuse.

The stages are not a validated industry standard or compliance certification. They are a practical order for checking decisions and deliverables that AX efforts often miss. Proceed in order, returning to earlier stages when operating results or new constraints require it.

```mermaid
flowchart LR
    S1["1. Goals and boundaries"] --> S2["2. Understand the current workflow"]
    S2 --> S3["3. Redesign the workflow"]
    S3 --> S4["4. Data and context"]
    S4 --> S5["5. Execution rules and controls"]
    S5 --> S6["6. Production deployment"]
    S6 --> S7["7. Workflow transition and role change"]
    S7 --> S8["8. Standardization and scale"]
    S8 -->|"Outcomes, failures, and operating feedback"| S1
```

## How to use it

- Do not fully document all eight stages before learning anything.
- Start with a small, low-risk scope and record the results.
- Do not raise autonomous execution when data, permissions, or recovery are not ready.
- Return to an earlier stage when operations reveal a new constraint.
- Do not force implementation when a stage's exit criteria are unmet.

## Stages

1. [Goals and boundaries](01-outcomes-and-boundaries.md)
2. [Understand the current workflow](02-workflow-discovery.md)
3. [Redesign the workflow](03-process-redesign.md)
4. [Data and context](04-data-and-context.md)
5. [Execution rules and controls](05-execution-contracts.md)
6. [Production deployment](06-production-deployment.md)
7. [Workflow transition and role change](07-adoption-and-change.md)
8. [Standardization and scale](08-standardization-and-scale.md)

## Runnable code lab and capstone crosswalk

Practice the design and control rules for each lifecycle stage directly in the runnable [`labs/`](../../labs/README.md) (`AX Desk v0.1`→`v1.0`) and [`capstone/`](../../capstone/README.md) (AX DocOps Workbench).

| Lifecycle stage | Matching code labs (`labs/`) | Capstone and skills link |
|---|---|---|
| 1. [Goals and boundaries](01-outcomes-and-boundaries.md) · 2. [Understand the current workflow](02-workflow-discovery.md) | [`01-discovery`](../../labs/01-discovery/README.md) (ticket profiling, rule baseline, ROI) | — |
| 3. [Redesign the workflow](03-process-redesign.md) | [`02-process-redesign`](../../labs/02-process-redesign/README.md) (state machine & approval gates), [`03-reliable-automation`](../../labs/03-reliable-automation/README.md) (idempotent settlement & DLQ) | [`capstone/`](../../capstone/README.md) (document converter adapter boundary) |
| 4. [Data and context](04-data-and-context.md) | [`04-llm-engineering-eval`](../../labs/04-llm-engineering-eval/README.md), [`05-local-llm-serving`](../../labs/05-local-llm-serving/README.md), [`06-enterprise-rag`](../../labs/06-enterprise-rag/README.md) | [`capstone/`](../../capstone/README.md) (`is_latest` versioning & pre-retrieval ACL) |
| 5. [Execution rules and controls](05-execution-contracts.md) | [`07-agents-and-mcp`](../../labs/07-agents-and-mcp/README.md), [`08-hitl-workflows`](../../labs/08-hitl-workflows/README.md), [`09-enterprise-security`](../../labs/09-enterprise-security/README.md) | [`capstone/`](../../capstone/README.md) (`legal`/`exec` approval queue & audit logs) |
| 6. [Production deployment](06-production-deployment.md) · 7. [Workflow transition and role change](07-adoption-and-change.md) | [`10-llmops-operations`](../../labs/10-llmops-operations/README.md) (OTel tracing, canary, auto-rollback, `IncidentMemo`) | [`capstone/`](../../capstone/README.md) (local run & Replay/Live switch) |
| 8. [Standardization and scale](08-standardization-and-scale.md) | [`labs/shared/eval_runner.py`](../../labs/shared/eval_runner.py) (shared evaluation harness) | [`skills/`](../../skills/README.md) (`hwpx-kit`, `kr-public-api` reuse) |

## Shared completion questions

- Who uses the workflow outcome, and who is ultimately accountable?
- Can another person inspect the input and output?
- Are prohibited AI actions and human approval points explicit?
- Can failures be detected, stopped, and recovered?
- Do the recorded results show whether the new workflow is better than the old one?
- Can operating responsibility be handed over?
- Have reusable and disposable parts been distinguished for the next workflow?
