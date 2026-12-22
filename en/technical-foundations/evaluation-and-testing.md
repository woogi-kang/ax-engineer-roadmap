# Evaluation and Testing

## Why it matters

Inputs, retrieval, models, prompts, tools, policies, and external systems jointly produce workflow outcomes. A few good examples cannot reveal change impact. Without evaluation, model and workflow failures cannot be separated and versions cannot change safely.

## What to know

- Workflow success versus model-quality metrics
- Normal, edge, failure, and adversarial cases
- Deterministic, human, and model-assisted judgments
- Stage-level evaluation of retrieval, generation, tool choice, and action
- Offline and production evaluation
- Regression evaluation and change approval
- Sampling, missingness, bias, and rater agreement
- Cost, latency, and safety metrics

## How to decide

### Automated versus human judgment

Use deterministic checks for format, required values, prohibited content, and exact answers. Use a written rubric and representative examples for meaning, tone, and workflow fit. Treat model judging as assistance and compare it with human decisions.

### Offline versus production

Offline evaluation supports fast pre-change comparison. Production evaluation reveals real input distribution, corrections, exceptions, latency, and cost. Confirm privacy and usage rights before adding production data to eval sets.

### Final state and repeated runs

Judge completion claims separately from actual workflow results. For a booking task, check the reservation and duplicates in the source system as well as the response. Run each case repeatedly and retain trial counts, successes, critical failures, and cost and latency distributions. Keep statistical metrics and error-rate denominators explicit:

- **`pass@k` vs `pass^k`**: `pass@k` measures the probability that at least one of `k` trials succeeds (capability ceiling), whereas `pass^k` measures the probability that **every** one of `k` trials succeeds (production reliability). Even at 90% single-trial accuracy, `pass^5` drops to ~59%. Never mix these two numbers. [Anthropic's agent evaluation guide](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) explains these distinctions (published 2026-01-09; rechecked 2026-12-17).
- **Explicit denominator (`false_auto_guide_rate`)**: Compute false auto-guide rate over **auto-guided tickets (`true_auto_guide + false_auto_guide`)**, not over all tickets. At 30% auto-coverage, dividing by total tickets understates customer-facing misguidance risk by more than 3×.

For independent trials, restore the same initial data before each attempt and isolate prior records, caches, and external changes. Keep duplicate-request and reconnection tests as separate scenarios that deliberately retain state.

Choose repetition counts and samples for the workflow's risk and cost. First verify that graders distinguish known correct and failed results, then retain per-case traces. Do not translate synthetic-data results into organizational productivity claims.

### Golden vs Holdout governance and LLM-as-a-Judge calibration

| Split | Purpose | Access and refresh rules |
|---|---|---|
| **Golden set** | Prompt, retrieval, and tool iteration plus fast dev regression | Visible to implementers; balanced across normal, edge, failure, and adversarial cases |
| **Holdout set** | Final pre-release gate adjudication | Held out during tuning; refreshed periodically with newly collected production cases that were not used for any fix, under version control (failures used for a fix go to the Golden set) |

When using an LLM-as-a-Judge as an auxiliary scorer, calibrate it against human judgment before trusting its output:
- **Inter-rater agreement**: Compare against a double-annotated human sample (at least 30–50 cases) and verify **Cohen's κ ≥ 0.75** before enabling the judge in CI. The 30–50 cases and 0.75 are starting criteria set by this roadmap, not values taken from an external standard. Adjust them to the workflow's risk and record why. κ removes the agreement expected by chance (`p_e`) from the observed agreement (`p_o`): `κ = (p_o − p_e) ÷ (1 − p_e)`. The [evaluation design lesson](https://axroadmap.com/ax/evaluation/) (Korean) works through an example.
- **Bias mitigation**: Flip A/B order in pairwise comparisons to catch position bias, control verbosity bias explicitly in the rubric, and separate judge and generator model families when feasible to limit self-preference.

### CI release gates and evaluation harnesses

Encode hard failure blocks alongside latency and coverage thresholds in CI rather than relying on a single average score:

```yaml
release_gate:
  dataset_split: holdout
  version: ax-desk-holdout-v1.2
  thresholds:
    max_false_auto_guide: 0        # Hard gate: zero false auto-guides allowed
    min_auto_coverage: 0.30        # True auto-guide share of total volume
    min_schema_compliance: 0.98    # JSON Schema validity rate
    min_evidence_grounding: 1.00   # Verbatim source-evidence match rate
    max_fallback_rate: 0.05        # Cap on parse/timeout fallbacks
    max_p95_latency_ms: 1500       # Ceiling on the full time of one classification call (p95)
    min_pass_pow_3: 0.95           # All-3-of-3 trial consistency
```

`max_p95_latency_ms` is the time until one classification call finishes. It measures a different span from the [p95 time to first token of 1.5 s and end-to-end latency of 8.0 s](./production-operations.md#quantitative-slos-cost-controls-and-automatic-rollback) in the operations document. Time to first token ends when the answer starts to appear, and end-to-end latency covers the whole request including retrieval and tool calls. Do not swap them even when the numbers match.

`ReleaseGate` in [`labs/shared/eval_runner.py`](../../labs/shared/eval_runner.py) has only the first five criteria. Passing the last two (`max_p95_latency_ms`, `min_pass_pow_3`) as they are raises `TypeError`. The labs also have no code that reads the YAML or runs the same case several times. The `gate.py` below reads the YAML, runs the evaluation three times, and judges the last two criteria as well. Save the YAML above as `release_gate.yaml` and put both files in `labs/04-llm-engineering-eval/solution/`.

```python
import sys
from pathlib import Path

import yaml

LABS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LABS))
from classifier import classify_ticket
from shared.eval_runner import ReleaseGate, load_tickets, run_eval
from shared.providers import MockProvider

gate_file, model = sys.argv[1:3]
conf = yaml.safe_load(Path(gate_file).read_text(encoding="utf-8"))["release_gate"]
limits = conf["thresholds"]
max_p95 = limits.pop("max_p95_latency_ms")  # not in ReleaseGate, handled separately
min_pass3 = limits.pop("min_pass_pow_3")

split = conf["dataset_split"]
tickets = load_tickets(LABS / "shared/datasets/ax_desk_tickets.jsonl", split=split)
correct = {t.ticket_id: [] for t in tickets}
provider = MockProvider(model)


def classify(ticket):
    out = classify_ticket(ticket, provider)
    correct[ticket.ticket_id].append(out.predicted_label == ticket.expected_label)
    return out


reasons = []
for n in (1, 2, 3):  # run the same cases three times
    report = run_eval(model_name=model, tickets=tickets, classify_fn=classify, split_label=split)
    failed = report.check_gate(ReleaseGate(**limits))[1]
    if report.p95_latency_ms > max_p95:
        failed.append(f"p95_latency_ms={report.p95_latency_ms} exceeds max {max_p95}")
    reasons += [f"trial {n}: {reason}" for reason in failed]

pass3 = sum(all(results) for results in correct.values()) / len(correct)  # count only cases correct in all three
if pass3 < min_pass3:
    reasons.append(f"pass^3={pass3:.2%} below min {min_pass3:.2%}")

print("\n".join(reasons) or f"Passed: pass^3={pass3:.2%}")
sys.exit(1 if reasons else 0)
```

```bash
cd labs/04-llm-engineering-eval/solution
uv run --no-project --with pyyaml python gate.py release_gate.yaml mock-aggressive-v1
echo $?
```

```text
trial 1: false_auto_guide=2 exceeds max 0
trial 2: false_auto_guide=2 exceeds max 0
trial 3: false_auto_guide=2 exceeds max 0
pass^3=90.00% below min 95.00%
1
```

With `mock-safe-v1` it prints `Passed: pass^3=100.00%` and the exit code is `0` (PyYAML 6.0.5, run 2026-12-22). The mock model gives the same answer every time, so here `pass^3` equals the accuracy of a single run. Connect a real model to see cases whose answers change. CI marks the check as failed when the exit code is not `0`. The [automated evaluation lesson](https://axroadmap.com/chapters/172-eval-ci/) (Korean) covers attaching it to pull requests.

OpenAI's hosted Evals platform shut down on `2026-11-30`, and the legacy `openai/evals` repository alone no longer reflects modern agent and CI evaluation workflows. Select actively maintained open-source harnesses by use case:

| Harness | Strengths | Primary fit |
|---|---|---|
| **Promptfoo** | Declarative YAML regression suites, red-teaming, CI gate checks | PR regression blocking for prompt, model, and tool changes |
| **UK AISI Inspect AI** | Multi-step agent sandboxes, tool execution, repeated-trial evals | Agent loops, authority, security, and recovery scenarios |
| **DeepEval** | `pytest` integration and RAG faithfulness/schema assertions | Python backend and RAG pipeline unit/CI tests |
| **Langfuse** | Production trace capture → failure curation → offline dataset replay | Closing the loop between production ops (P4) and offline regressions |

### What makes a version?

Record model, API, SDK, prompt, tool, execution-code (harness), context-policy, and evaluation-set versions together. When one changes, compare under identical inputs and authority. Give missing approval, duplicate writes, and unauthorized new work started after a cancellation request their own critical-failure gates, separate from average quality scores. Distinguish these from late completion of external work started before the request. Reconcile that result with the source system and recover within approved scope or hand it off.

## Practice

1. Collect representative real or public inputs.
2. Classify normal, edge, failure, and adversarial cases.
3. Define expected outcomes, rubrics, and raters.
4. Measure retrieval, generation, tool use, and workflow result separately.
5. Compare changes on the same set.
6. Review disagreements and revise the rubric.
7. Turn production failures into reproducible cases.
8. Repeat runs with lost constraints after compaction, expired approval, disconnection, partial success, and cancellation requests. Record final state and human correction time.

Runnable repository code labs and eval runner:
- Golden/Holdout split, structured output and source-grounding verification, 3-mode provider eval: [`labs/04-llm-engineering-eval/`](../../labs/04-llm-engineering-eval/README.md)
- Explicit-denominator `false_auto_guide_rate` and `ReleaseGate` (first five criteria in the YAML above) reference implementation: [`labs/shared/eval_runner.py`](../../labs/shared/eval_runner.py)

## Evidence

- Eval-set provenance and scope
- Rubric and judging role
- Baseline and changed results
- Failure taxonomy and examples
- [Total cost per accepted completed workflow](production-operations.md#total-cost-per-completed-workflow), latency, and safety comparison
- Per-case trial counts, final source state, and grader-validation results
- Regression block or exception approval
- Production-to-evaluation feedback history

## Failure patterns

- Hiding severe failures behind an average
- Selecting only easy normal cases
- Treating model-judge scores as absolute truth
- Combining retrieval and generation failure
- Ignoring user correction burden
- Using evaluation data without privacy and publication rights

## Collaborators

- Workflow owner: success, refusal, and human-judgment criteria
- Users: representative cases and correction burden
- Data and security: eval-data use
- Operations: regression blocks and emergency exceptions

## Sources

- [`PRIMARY_OFFICIAL` Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) (published 2026-01-09; rechecked 2026-12-17)
- [`PRIMARY_REPOSITORY` Promptfoo](https://github.com/promptfoo/promptfoo) · [UK AISI Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) · [DeepEval](https://github.com/confident-ai/deepeval) · [Langfuse](https://github.com/langfuse/langfuse) (verified 2026-12-17; replacing legacy `openai/evals` after the `2026-11-30` shutdown of OpenAI's hosted Evals platform)
- [`PRIMARY_OFFICIAL` NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) (rechecked 2026-12-17)
- [`PRIMARY_REPOSITORY` AI Agents evaluation content](https://github.com/nilbuild/developer-roadmap/tree/master/roadmaps/ai-agents/content)
