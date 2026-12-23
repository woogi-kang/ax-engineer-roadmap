# Technical Foundations for AX Engineers

This directory covers the technical judgments AX Engineers need to build, deploy, and operate workflow systems safely. Products and frameworks are implementation choices rather than the roadmap's core competencies.

## Apply this principle first

Complexity is not proficiency.

```text
Deterministic rule
→ retrieval or classification
→ draft or recommendation
→ action after human approval
→ bounded automatic action
→ Agent Loop only when necessary
```

Keep the simpler design if it meets success criteria. Model, framework, and cloud names are current implementation choices rather than core competencies.

## Seven areas

| Area | Core question |
|---|---|
| [Software and APIs](software-and-api.md) | Can existing systems be connected without losing state, permissions, and failure handling? |
| [LLM Foundations](llm-foundations.md) | Can model nondeterminism, context, cost, and limits be translated into workflow conditions? |
| [Agent Systems](agent-systems.md) | Can you justify iterative reasoning and define stop and memory boundaries? |
| [Tool Calling and MCP](tools-and-mcp.md) | Can validation, policy, permission, and approval sit between model output and action? |
| [Evaluation and Testing](evaluation-and-testing.md) | Can normal, edge, and failure cases judge changes consistently? |
| [Production Operations](production-operations.md) | Can quality, cost, latency, and failure be detected, stopped, and recovered? |
| [Security and Privacy](security-and-privacy.md) | Can data and action authority be controlled across the lifecycle? |

## Runnable codebase crosswalk (`labs/`, `skills/`, `capstone/`)

Each technical foundation maps directly to runnable Python code labs (`cd labs && pytest`, 116 tests) and the reusable skills and capstone workbench (`pytest skills/tests capstone/tests`). Passing local code labs verifies engineering mechanics and does not replace production sign-off for P1–P5.

| Foundation area | Matching code labs (`labs/`) | Skills and capstone references |
|---|---|---|
| [Software and APIs](software-and-api.md) | [`01-discovery`](../../labs/01-discovery/README.md), [`02-process-redesign`](../../labs/02-process-redesign/README.md), [`03-reliable-automation`](../../labs/03-reliable-automation/README.md) | [`capstone/`](../../capstone/README.md) (FastAPI + SQLite + converter adapter) |
| [LLM Foundations](llm-foundations.md) | [`04-llm-engineering-eval`](../../labs/04-llm-engineering-eval/README.md), [`05-local-llm-serving`](../../labs/05-local-llm-serving/README.md), [`06-enterprise-rag`](../../labs/06-enterprise-rag/README.md) | [`capstone/`](../../capstone/README.md) (latest-version indexing & pre-retrieval ACL) |
| [Agent Systems](agent-systems.md) | [`07-agents-and-mcp`](../../labs/07-agents-and-mcp/README.md), [`08-hitl-workflows`](../../labs/08-hitl-workflows/README.md) | [`skills/`](../../skills/README.md) (`SKILL.md` procedure packaging) |
| [Tool Calling and MCP](tools-and-mcp.md) | [`07-agents-and-mcp`](../../labs/07-agents-and-mcp/README.md) | [`skills/hwpx-kit`](../../skills/hwpx-kit/SKILL.md), [`skills/kr-public-api`](../../skills/kr-public-api/SKILL.md) |
| [Evaluation and Testing](evaluation-and-testing.md) | [`04-llm-engineering-eval`](../../labs/04-llm-engineering-eval/README.md), [`shared/eval_runner.py`](../../labs/shared/eval_runner.py) | [`labs/README.md`](../../labs/README.md) (all 116 tests) |
| [Production Operations](production-operations.md) | [`10-llmops-operations`](../../labs/10-llmops-operations/README.md) | [`capstone/`](../../capstone/README.md) (`audit_logs`) |
| [Security and Privacy](security-and-privacy.md) | [`09-enterprise-security`](../../labs/09-enterprise-security/README.md) | [`skills/`](../../skills/README.md), [`capstone/`](../../capstone/README.md) |

## Shared practice criteria

These documents define implementation exercises and exit criteria. Updating a document does not establish that an integration or operating result has been verified.

- Version the execution code (harness) that connects model calls, tools, and recovery. Compare model, API, SDK, tool, prompt, and context-policy changes on the same evaluation set.
- Persist identifiers and state for long-running work. Test additional input, approval expiry, reconnection, cancellation requests, and external-result reconciliation.
- Verify both the response and the final state in the source system. Retain repeated runs and failures.
- Compare [total cost per accepted completed workflow](production-operations.md#total-cost-per-completed-workflow). Include failed attempts, retries, human review, and rework.

Distinguish official specifications, optional extensions, vendor beta features, and future proposals. Recheck and record support in the intended Host, Server, and SDK before implementation.

## Depth by role

- **AX Engineer:** implement, test, deploy, and retain operating records.
- **Business practitioner:** explain workflow criteria, acceptance, and approval boundaries.
- **Leader and decision owner:** ask the questions needed for investment, accountability, vendor, and stop decisions.
- **Data, security, and operations partner:** co-design data use, access, observability, and incident response.

## Technical node completion

Each document answers:

```text
Why it matters
What to know
How to decide
What to practice
What evidence to produce
Which failures to avoid
Who must agree
Which sources were checked
```

Reading is not completion. Reproduce workflow constraints and failures in the [Practice Projects](../projects/README.md).
