# AX Use-Case Scorecard

## Scoring

Score each item from `1 to 5`. Do not decide from the total alone. Hold a candidate if risk, data, or recoverability falls below a mandatory threshold.

| Criterion | 1 point | 3 points | 5 points | Weight |
|---|---|---|---|---:|
| Workflow value | Convenience | Team productivity or quality | Core cost, revenue, or risk | 3 |
| Frequency | Rare | Weekly or monthly | Daily or continuous | 2 |
| Problem evidence | Opinion only | Some records | Baseline and recurring evidence | 3 |
| Data readiness | Access and definitions unknown | Requires some preparation | Owner, contract, and access confirmed | 3 |
| Evaluability | Hard to adjudicate | Human review possible | Repeatable evaluation set possible | 3 |
| Recoverability | Hard to reverse | Manual correction possible | Immediate stop and recovery possible | 3 |
| Integration difficulty | Core-system change | Some integration required | Can begin with read or propose | 2 |
| Adoption readiness | No accountable owner | Bounded users | Owner, users, and operators confirmed | 3 |
| Reuse potential | One-off | Similar workflows exist | Shared pattern across workflows | 1 |

## Candidate comparison

| Candidate | Value | Frequency | Evidence | Data | Evaluation | Recovery | Integration | Adoption | Reuse | Weighted total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A |  |  |  |  |  |  |  |  |  |  |
| B |  |  |  |  |  |  |  |  |  |  |
| C |  |  |  |  |  |  |  |  |  |  |

## Cost and workflow outcomes

For each candidate, record workflow volume and costs for the same period. Include review, rework, incident response, licenses, and integration as well as model usage. Record the allocation basis for one-time implementation costs. For unknown items, distinguish estimates and name the person who will verify them.

| Candidate | Completed workflows that passed review | Total cost | Cost per completed workflow | Manual baseline | Unknowns and owner |
|---|---:|---:|---:|---|---|
| A |  |  |  |  |  |
| B |  |  |  |  |  |
| C |  |  |  |  |  |

Count unique completions confirmed by the source system and reviewer. Include failures and retries in total cost. Do not calculate a unit cost when there are zero completions. Record the formula and before-and-after comparison in the [experiment card](experiment-card.md).

## Mandatory gates

- [ ] The process owner and users are confirmed.
- [ ] The current state can be measured or observed.
- [ ] A data owner and access path exist.
- [ ] High-risk actions can be excluded from the initial scope.
- [ ] Failures can be detected and handled manually.
- [ ] Reviewers and operators are named, and correction and rework burden can be measured.
- [ ] Cost limits and stop conditions for quality, authority, and recovery are agreed.
- [ ] A thin end-to-end slice can be built within two to four weeks.

## Decision

| Field | Content |
|---|---|
| Selected candidate |  |
| Selection reason |  |
| Hold or rejection reasons |  |
| Initial scope |  |
| Non-goals |  |
| Revisit condition |  |

## Worked example (Comparing three AX Desk candidates — synthetic baseline)

This worked example scores three synthetic candidates grounded in [`labs/01-discovery/`](../../labs/01-discovery/README.md) and [`capstone/`](../../capstone/README.md) (illustrative baseline, not live organizational results).

| Candidate | Value(×3) | Freq(×2) | Evidence(×3) | Data(×3) | Eval(×3) | Recovery(×3) | Integ(×2) | Adoption(×3) | Reuse(×1) | Weighted total (/115) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **A. Returns & shipping triage with cited draft** (`A1→A3`) | 4 | 5 | 4 | 4 | 5 | 5 | 4 | 4 | 4 | **100** |
| **B. Instant automated refund payout** (`A4`) | 5 | 4 | 4 | 3 | 4 | 1 | 2 | 2 | 2 | **71 (Hold)** |
| **C. Internal `.hwpx` spec & policy review assist** (`A2→A3`) | 4 | 3 | 3 | 4 | 4 | 5 | 4 | 4 | 5 | **91** |

- **Selected candidate**: **A (Returns & shipping triage)** — starts safely with read/propose scope, allows a repeatable P1 evaluation set within 2–4 weeks, and reverts immediately to the manual queue on error.
- **Hold reason (Candidate B)**: Despite high business value, immediate money movement fails the mandatory **recoverability gate (1 point)** and is excluded from initial automation.
- **Second-workflow candidate (Candidate C)**: Strong P5 reuse target ([`capstone/`](../../capstone/README.md)) to test whether pre-retrieval ACL, citation checks, and HITL approval queues transfer cleanly across domains.
