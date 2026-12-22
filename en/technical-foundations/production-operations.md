# Production Operations and Observability

## Why it matters

A prototype demonstrates successful runs. Operations must detect failed runs, identify impact, and keep work moving. Observe model quality, system reliability, cost, approval wait, and correction burden together.

## What to know

- Logs, metrics, and traces
- Workflow and run identifiers
- SLIs, SLOs, and error budgets
- Quality, latency, and cost limits
- Alerts and ownership
- Deployment, feature disablement, and rollback
- Retries, queues, partial success, and reconciliation
- Incident response, postmortem, and manual fallback

## How to decide

### Logs, metrics, and traces

One request leaves three kinds of record. This example is the request that handled ticket `T-2026-041`.

```text
Log: one event on one line
  {"time":"2026-12-22T01:00:01.850Z","level":"INFO","trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","workflow_id":"T-2026-041","event":"ticket_classified","latency_ms":1850}

Metric: numbers summed over many requests
  ax_requests_total{status="ok"} 3293
  ax_requests_total{status="error"} 40

Trace: one request split into a tree of spans
  handle_ticket T-2026-041            0 to 1,850 ms
  ├─ execute_tool list_returns       10 to   190 ms
  └─ chat claude-sonnet-4-6         210 to 1,830 ms
```

Use the metric to see whether failures are rising, the trace to find the slow or failed span, and the log to read the reason at that moment. Put the same `trace_id` and workflow ID in logs and traces so that you can move between them. Do not put the workflow ID in a metric label, because that adds one time series per request. Label metrics only with fields that have few values, such as status and model.

### What to record

Prefer structured spans aligned with **OpenTelemetry GenAI Semantic Conventions (`gen_ai.*`)** over complete conversation storage. The conventions are still in Development status, so attribute names can change. Record the convention version you follow with the spans. The names below are from v0.1.0 (released 2026-11-21), checked 2026-12-22.

| Standard / AX attribute | Example value | Purpose |
|---|---|---|
| `gen_ai.operation.name` | `chat`, `execute_tool`, `embeddings` | Separate inference, tool execution, and embedding spans |
| `gen_ai.provider.name` | `anthropic`, `openai`, `vllm` | Isolate latency and errors by provider or local runtime |
| `gen_ai.request.model` | `claude-sonnet-4-6`, `qwen2.5-7b-q4` | Track regressions by model and quantization revision |
| `gen_ai.usage.input_tokens` / `output_tokens` | `1840` / `215` | Measure token spend |
| `gen_ai.usage.cache_read.input_tokens` | `1200` | Input tokens read from the cache; spend and prompt-cache hit rate |
| `gen_ai.response.time_to_first_chunk` | `0.62` (seconds) | Time to the first output chunk when streaming; used as TTFT |
| `gen_ai.tool.name` | `list_returns` | Break down tool success, blocks, and latency |
| `error.type` | `timeout`, `policy_blocked`, `400` | Separate transient failures from contract or policy denials |
| `ax.workflow_name` / `ax.workflow_id` / `ax.external_job_id` / `ax.harness_version` | `ax-desk-triage` / `T-2026-041` / `B-71` / `v0.9.2` | Correlate workflow, subagent, and source-system outcomes |

Example metadata-only OTLP `resourceSpans` JSON payload:

```json
{
  "resourceSpans": [
    {
      "resource": {
        "attributes": [
          { "key": "service.name", "value": { "stringValue": "ax-desk-worker" } },
          { "key": "ax.harness_version", "value": { "stringValue": "v1.0.3" } }
        ]
      },
      "scopeSpans": [
        {
          "schemaUrl": "https://opentelemetry.io/schemas/semconv-genai-dev/0.1.0-dev",
          "spans": [
            {
              "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
              "spanId": "00f067aa0ba902b7",
              "parentSpanId": "b7ad6b7169203331",
              "name": "chat claude-sonnet-4-6",
              "kind": 3,
              "startTimeUnixNano": "1797901200210000000",
              "endTimeUnixNano": "1797901201830000000",
              "attributes": [
                { "key": "gen_ai.operation.name", "value": { "stringValue": "chat" } },
                { "key": "gen_ai.provider.name", "value": { "stringValue": "anthropic" } },
                { "key": "gen_ai.request.model", "value": { "stringValue": "claude-sonnet-4-6" } },
                { "key": "gen_ai.request.stream", "value": { "boolValue": true } },
                { "key": "gen_ai.response.time_to_first_chunk", "value": { "doubleValue": 0.62 } },
                { "key": "gen_ai.usage.input_tokens", "value": { "intValue": "1840" } },
                { "key": "gen_ai.usage.cache_read.input_tokens", "value": { "intValue": "1200" } },
                { "key": "gen_ai.usage.output_tokens", "value": { "intValue": "215" } },
                { "key": "ax.workflow_name", "value": { "stringValue": "ax-desk-triage" } },
                { "key": "ax.workflow_id", "value": { "stringValue": "T-2026-041" } },
                { "key": "ax.policy_version", "value": { "stringValue": "policy-v3" } }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

The conventions recommend `{operation} {model}` as the span name, so the business name goes in `ax.workflow_name`. A `kind` of `3` marks the calling side (CLIENT). This one span gives the model call time, plus the time to first token and cache hit rate used in the SLO table below.

```text
model call time     = (endTimeUnixNano - startTimeUnixNano) / 1,000,000 = 1,620 ms
time to first token = gen_ai.response.time_to_first_chunk = 0.62 s
cache hit rate      = cache_read.input_tokens / input_tokens = 1200 / 1840 = 65.2%
```

Measure end-to-end latency from the top span (`handle_ticket`), not from the model call. `input_tokens` in the Claude API leaves out tokens read from or written to the cache. Set the convention's `gen_ai.usage.input_tokens` to the sum including `cache_read_input_tokens` and `cache_creation_input_tokens`; otherwise the hit rate can exceed 100%.

Minimize personal and confidential data and define retention and access.

Connect the workflow ID to parent runs, subagents, tool calls, and external job IDs. Deduplicate redelivered records and flag missing links. Claude's OpenTelemetry export entered beta on 2026-10-14 and left beta on 2026-12-16. It defaults to metadata-only collection. Check release status and the chosen provider's collection and retention terms separately. [Official guide](https://platform.claude.com/docs/en/manage-claude/opentelemetry), [release record](https://platform.claude.com/docs/en/release-notes/overview) (rechecked 2026-12-22).

### Total cost per completed workflow

Define the comparison period and workflow scope, then calculate:

```text
Total cost per accepted completed workflow
= total cost for the scope / accepted completed workflows, excluding duplicates
```

Include model, tool, infrastructure, failed-attempt, and retry costs; human review, rework, and operations; and fixed costs allocated to the same period and scope. Record labor rates and the fixed-cost allocation method. Disclose time not yet converted to cost and any excluded items separately.

Do not add failed-attempt or retry costs again if they are already included in usage charges. Record what each cost category includes to check for omissions and double counting.

The denominator is not API calls or drafts. If no workflow passes acceptance, report `N/A` and defer cost-efficiency conclusions. Compare the same workflow scope and acceptance criteria and disclose missing costs.

### Automatic retry

Retry automatically only when failure is transient and side-effect-free or deduplication is guaranteed. Reconcile action status before retrying money, messaging, or order changes.

### Stopping

Reduce or stop automation on prohibited outcomes, permission anomalies, quality degradation, cost- or loop-limit breaches, and source-system inconsistency. Define stop authority and user communication before deployment.

### Quantitative SLOs, cost controls, and automatic rollback

Define operating baselines with explicit SLI/SLO targets, denominators, and automated rollback triggers rather than vague goals (illustrative targets for an interactive/triage AX service; tune per workflow):

| SLI | Illustrative SLO target | Denominator | Automated action on breach |
|---|---|---|---|
| **p95 TTFT** | `<= 1.5s` | Successful responses | Inspect prompt-cache hit rate; route to lower-latency tier |
| **p95 end-to-end latency** | `<= 8.0s` | Completed runs (including tools) | Tighten tool timeouts; move slow paths to async queue |
| **System error rate** | `< 1.0%` | All runs | Block canary promotion; auto-rollback to prior stable version |
| **False auto-guide rate (FAGR)** | `0.0%` (audited sample) | Auto-guided runs only | Disable auto-guide feature flag immediately + emit `IncidentMemo` |
| **Prompt-cache hit rate** | `>= 60%` | Cache-eligible static-prefix requests | Alert on prefix instability (timestamps/dynamic IDs) |
| **Unit and period cost cap** | e.g., `<= $5.00` per 1,000 tickets | Accepted completed workflows | Trip step/dollar circuit-breaker; route overflow to manual queue |

An error budget is the amount of failure allowed while still meeting the SLO. With 10,000 requests a month and an error-rate target of 1.0%, the calculation is as follows (illustrative numbers).

```text
monthly error budget   = 10,000 × 1.0% = 100 requests
handled by day 10      = 3,333 requests, 40 failed (1.2% error rate)
budget used            = 40 / 100 = 40%   (10 / 30 = 33% of the period has passed)
month end at this pace = 40 × 3 = 120 requests   (20 over budget)
```

When the budget shrinks faster than the period passes, pause canary promotion and look for the cause before the limit is reached. When the budget is used up, hold new feature releases and work on stability first. A target of `0.0%`, such as the false auto-guide rate, has no budget, so a single case triggers the block.

Three operational levers that keep quality and spend aligned:
- **Tiered model routing**: Route deterministic rules first, then small/fast classifiers, escalating to frontier models only on low-confidence or complex exceptions.
- **Prompt-cache hit-rate monitoring**: A sudden hit-rate drop after deployment indicates prefix churn and immediately spikes both TTFT and input token spend.
- **Canary comparison and circuit-breaker auto-rollback**: Block promotion and revert automatically whenever a canary breaches `FAGR`, error rate, `p95` latency, or cost limits relative to stable. Require an `IncidentMemo` (cause, affected count, remediation status) and named approver sign-off before re-enabling.

## Practice

1. Trace one run across service boundaries.
2. Measure quality, cost, latency, errors, and approval wait.
3. Inject API failure, model failure, stale data, and permission denial.
4. Trigger an alert and disable automation.
5. Switch to a prior version or manual workflow.
6. Reconcile missing and duplicate results.
7. Have an operator perform the procedure without the implementer.
8. Reproduce approval waits, reconnection, cancellation requests, and late tool results, then reconcile external state.
9. Calculate total cost per accepted completed workflow for the same scope. Check the effect of duplicate records and failed attempts on the calculation.

Runnable repository code lab:
- OTel-compatible tracing, explicit-denominator SLI/SLO, canary comparison, circuit breaker, automatic rollback, and `IncidentMemo`: [`labs/10-llmops-operations/`](../../labs/10-llmops-operations/README.md)

## Evidence

- Observability fields and retention policy
- Dashboard or status report
- Workflow-to-child-run and external-result mapping, cost numerator, denominator, and allocation basis
- SLO and alert thresholds
- Failure, stop, and recovery drill
- Manual fallback and reconciliation
- Incident review and prevention decision
- Operating handoff

## Failure patterns

- Treating full conversation storage as audit and observability
- Monitoring only model errors
- Alerts without an owner and recovery procedure
- A rollback document that has never been executed
- Retrying already successful external actions

## Collaborators

- Workflow owner: business impact and manual priority
- Privacy and security: recording, retention, and access
- System owner: incident and reconciliation
- Leader: SLO, cost cap, and stop authority

## Sources

- [`PRIMARY_OFFICIAL` OpenTelemetry Semantic Conventions for Generative AI](https://github.com/open-telemetry/semantic-conventions-genai) (verified 2026-12-22)
- [`PRIMARY_OFFICIAL` OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/) — rechecked 2026-12-17
- [`PRIMARY_OFFICIAL` OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/) — rechecked 2026-12-17
- [`PRIMARY_REPOSITORY` AI Agents logging and tracing content](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
