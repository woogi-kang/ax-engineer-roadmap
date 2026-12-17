# Agent Systems

## Why it matters

An agent observes state, selects actions, calls tools, and reviews results. Iteration can help with open-ended workflows, but it increases cost, latency, unpredictability, and permission risk.

## What to know

- Agent Loop: observe, decide, act, review
- Tool selection and tool-result interpretation
- State, checkpoints, and stop conditions
- Planner–Executor, ReAct, DAG, and related patterns
- Single and multi-agent systems
- Short-term task state and long-term memory
- Step, time, and cost limits
- Human handoff and approval

## How to decide

Before using an Agent Loop, ask:

- Are the steps and branches not known in advance?
- Does each next action depend on the previous result?
- Would a deterministic workflow require unmanageable exceptions?
- Can every action be independently validated and reversed?
- Can steps, cost, time, and tools be bounded?

If not, prefer fixed workflows, retrieval and classification, or draft and approval.

### Multiple agents

Use them only when separation clarifies ownership and evaluation. Avoid assigning names to duplicate model calls or creating a graph that obscures root causes.

Define each subagent's input, result format, tools, time, and cost limit. The parent reviews missing, conflicting, and failed results and remains accountable for the final outcome. Delegation does not widen human-approved authority.

In multi-agent graphs (including A2A delegation), guard against four recurring failure modes with a typed handoff contract:

| Failure mode | Mechanism | Control |
|---|---|---|
| **Context and cost amplification across hops** | Forwarding full transcripts across hops causes quadratic token and latency growth | Pass structured `verified_facts`, `open_questions`, and source IDs instead of raw history; decrement `budget_remaining_usd` per hop |
| **Cascading failures (OWASP `ASI08`)** | An upstream hallucination or poisoned tool payload flows unchecked into downstream writes | Place schema and evidence gates between hops; requery source systems before high-impact writes |
| **Cycle and deadlock** | Agents A and B repeatedly re-delegate to each other or stall waiting for replies | Enforce `max_hops` (e.g., 3), `visited_agents` cycle guard, and per-hop lease timeouts with human handoff |
| **Authority and identity drift (`ASI03` / `ASI07`)** | A subagent invokes tools beyond parent approval or spoofs delegator identity | Enforce monotonic scope narrowing and signed `parent_run_id` delegation envelopes |

```json
{
  "handoff_id": "ho-20261217-04",
  "parent_run_id": "run-9f31a",
  "from_agent": "triage-planner",
  "to_agent": "return-policy-checker",
  "hop_depth": 1,
  "max_hops": 3,
  "allowed_tools": ["list_returns", "get_policy_summary"],
  "budget_remaining_usd": 0.08,
  "verified_facts": ["order_id=O-17", "return_ids=[A,B]"],
  "open_questions": ["Confirm whether courier pickup windows conflict"]
}
```

### Long-running work and resumption

Persist the task identifier, current state, and last verified external result. Map this durable lifecycle state machine and practice table to the actual states of the chosen API or workflow store (SQLite, durable workflow engine, etc.).

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED
    SUBMITTED --> WORKING : "Worker assigned · run started"
    WORKING --> INPUT_REQUIRED : "Awaiting user input or human approval"
    INPUT_REQUIRED --> WORKING : "Input/approval received (version & TTL rechecked)"
    INPUT_REQUIRED --> CANCELLED : "Rejected · TTL expired · stop confirmed"
    WORKING --> COMPLETED : "Final source-system state reconciled"
    WORKING --> FAILED : "Budget/loop exceeded or unrecoverable error"
    WORKING --> CANCELLED : "Cancellation requested and actual stop confirmed"
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

| State | What to persist or verify |
|---|---|
| Working (`WORKING`) | Execution step, external job ID, remaining time and cost |
| Input required (`INPUT_REQUIRED`) | Question or approval target, response deadline, resumption conditions |
| Completed (`COMPLETED`) | Final source-system state and acceptance result |
| Failed (`FAILED`) | Successful partial work, cause, retry and manual scope |
| Cancelled (`CANCELLED`) | Confirmed stop and external changes already made |

Enforce step, time, and cost circuit-breakers in controller code rather than prompts:

```json
{
  "controller_limits": {
    "max_steps": 6,
    "max_wall_clock_sec": 45,
    "max_run_cost_usd": 0.25,
    "max_consecutive_tool_errors": 2,
    "block_duplicate_tool_call": true,
    "approval_ttl_sec": 900,
    "on_trip": "handoff_with_summary",
    "handoff_required_fields": ["verified_facts", "open_questions", "actions_taken", "stop_reason"]
  }
}
```

Record cancellation requests separately. An acknowledgment alone does not establish a cancelled task. MCP Tasks also uses cooperative cancellation and does not guarantee that work stops. [Tasks](https://modelcontextprotocol.io/extensions/tasks/overview) (moved to an official extension on 2026-07-28; rechecked 2026-12-17).

After reconnection, query status using the persisted task ID. Recheck approval if the target or data changed or approval expired. Reconcile an uncertain write with the source system before retrying it.

A managed environment is another option to compare. OpenAI released the Agents API as a public beta that manages sessions, context compaction, and recovery. Test authority, completion decisions, and operating handoff independently of that feature availability. [Agents API](https://developers.openai.com/api/docs/guides/agents-api/overview), [release record](https://developers.openai.com/api/docs/changelog) (released 2026-09-10; checked 2026-10-26).

### Memory

Separate source systems from agent memory. Long-term memory needs purpose, provenance, update, correction, deletion, and access policies. Do not store model summaries as verified facts.

### Reusing procedures through Skills

Package repeated procedures and references in `SKILL.md` and related files. Define applicable and inapplicable requests, required tools, failure handling, and acceptance checks. Agent Skills requires `name` and `description` in YAML frontmatter; its `allowed-tools` field is experimental. Check support and enforce actual authority in the execution environment. [Agent Skills specification](https://agentskills.io/specification) (checked 2026-10-26).

Agent Skills launched in October 2025 and became an open standard in December 2025; the AAIF donation was announced on 2026-10-22. Distinguish the feature's introduction from a governance change. [Official announcement](https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation) (published 2026-10-22; checked 2026-10-26). Before reuse in a second workflow, review provenance, versions, and dependencies, and test incorrect activation or conflicting procedures.

Use [P5's Skill reuse exercise](../projects/05-second-workflow-reuse.md#if-skill-reuse-is-selected) for the detailed comparison and exit criteria. Version, installation-review, and license fields in the [review card](../toolkit/reusable-skill-card.md) are separate roadmap records, not mandatory Agent Skills frontmatter. Non-adoption remains valid when deterministic code or documentation is sufficient.

## Practice

1. Implement the same problem as a fixed workflow and an Agent Loop.
2. Compare success, cost, latency, reproducibility, and diagnosis.
3. Bound steps, time, cost, and tools.
4. Inject tool errors, conflicting results, loops, and bad plans.
5. Stop and resume at checkpoints and hand off to a person.
6. Test memory correction and deletion.
7. Disconnect while approval is pending and resume the task after reconnection. Test expired approval and late tool results.
8. After cancellation, verify actual stopping and external changes. Inject subagent failures, conflicting results, and excess authority.
9. For any reusable Skill, compare applicable and inapplicable requests and verify preservation of approval and acceptance conditions.

Runnable repository code labs:
- Tool Guard (allowlist, duplicate-loop detection, step/cost budgets) and structured handoff controller: [`labs/07-agents-and-mcp/`](../../labs/07-agents-and-mcp/README.md)
- SQLite Durable HITL engine, idempotency-key (`K1→B-71`) recovery, optimistic version approval, and compensating transactions: [`labs/08-hitl-workflows/`](../../labs/08-hitl-workflows/README.md)

## Evidence

- Agent decision and simpler alternative comparison
- State, step, and stop schema, plus reconnection, cancellation, and partial-result reconciliation records
- Tool allowlist and step-level permissions
- Step, cost, and time limits
- Failure injection and handoff record
- Memory provenance, update, and deletion policy

## Failure patterns

- Choosing agents because they appear autonomous
- Letting the model decide completion without external stop rules
- Letting multiple agents store conflicting summaries as facts
- Mixing task state, long-term memory, and source data
- Treating a plan explanation as execution evidence

## Collaborators

- Workflow owner: permitted autonomous judgment
- Security: tool, data, and action authority
- Operations: limits, stop, resume, and handoff
- Data owner: memory provenance and lifecycle

## Sources

- [`PRIMARY_OFFICIAL` Model Context Protocol Tasks Extension](https://modelcontextprotocol.io/extensions/tasks/overview) (rechecked 2026-12-17)
- [`PRIMARY_OFFICIAL` OWASP GenAI Security Project (Agentic Applications Top 10)](https://genai.owasp.org/) (verified 2026-12-17)
- [`PRIMARY_REPOSITORY` AI Agents content: loop and architectures](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework)
