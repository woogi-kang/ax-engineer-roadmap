# Case: From corporate-card evidence to an approvable journal-entry draft

<!-- case-boundary:start -->
## Current scope and designed target

| Scope | Write impact | Autonomy | Related P stages |
|---|---|---|---|
| Current public artifact | No external write | A0 | None |
| Designed target | Draft only | A1-A2 | P1, P2, P3 |

Current values cover only what this repository can reproduce. A current P label identifies a stage with implemented functionality, not completion of all its exit criteria. The designed target is not yet an implemented scope or evidence of organizational outcomes.
<!-- case-boundary:end -->

The published assets are design documentation and metadata. The problem and current workflow below are exercise assumptions; no input set, executable code, execution logs, or acceptance results are published for this case yet. Target flows, evaluations, and deliverables describe work still to implement and verify.

The case-specific P-stage tables supplement the [common project exit criteria](../../projects/README.md). They do not waive P1's minimum evaluation count or independent review, and a P4 plan or readiness document does not establish a passed production pilot.

> Public-case use: The [public case-to-practice table](../../research/public-case-application-map.md) applies G11's OCR omissions and sensitive-data handling to receipt extraction checks and restricted storage. Source references and expert approval become conditions for the accountant's entry review.

Collecting card transactions and receipts is relatively easy to automate. The harder work is deciding which evidence is missing, which expense conflicts with company policy, and who confirms the account and cost allocation.

<!-- failure-cases:start -->
> Failure-case check: The [public AX failure and stop cases](../../research/ax-failure-cases.md) do not yet link a record directly to this workflow. Before turning this design into practice, answer the eight questions in the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design).
<!-- failure-cases:end -->

## 1. Case type and current evidence

- Type: workflow
- Domain: finance and procurement
- Current stage: simulation design
- Practice path: P1–P3
- External impact: draft journal entries only

The case uses synthetic transactions and receipts. It does not post entries to a live accounting system or decide tax treatment.

## 2. Problem and users

| Item | Description |
|---|---|
| Trigger | Card transaction received, personal expense submitted, receipt uploaded |
| Primary users | Spender, team approver, finance and accounting |
| Owners | The spender owns purpose; the team owner approves budget and policy; finance confirms account and accounting treatment |
| Common problems | Missing evidence, amount mismatch, duplicate submission, incorrect cost allocation, corrections concentrated near close |
| Failure impact | Incorrect entries, finance rework, delayed close, broken audit trail |

## 3. Target flow

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Collect card CSVs and receipt photos right before monthly close → spenders manually enter purpose and attendees in spreadsheets or chat → after team approval, finance checks amounts, duplicates, and policy exceptions by hand → manual journal entry in ERP.
- **Core bottlenecks**: Missing receipts, amount mismatches, and late cancellations cluster right before close, creating heavy finance rework, duplicate submissions, and broken audit trails when outdated policy versions are applied.

```text
Collect card transactions and expense requests
→ match receipts to candidate transactions
→ flag missing evidence, duplicates, and amount differences
→ check policy and budget with visible evidence
→ request clarification from the spender
→ obtain team approval
→ let finance confirm account and treatment
→ produce a sandbox journal-entry draft and audit record
```

## 4. Data and authoritative sources

| Information | Source | Quality checks |
|---|---|---|
| Card transaction | Card export or expense SaaS | Authorization, cancellation, partial cancellation, currency, merchant |
| Receipt and evidence | Evidence store | Amount, date, business identifier, original link |
| Purpose and allocation | Expense request | Project, team, attendees, explanation |
| Company policy | Approved policy document | Version, effective date, exception approver |
| Entry state | Accounting sandbox | Separate draft, approved, and posted states |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `expense_request_id` · `card_txn_id` | String | Blocks linking one card charge to multiple journal drafts |
| Input | `receipt_source_hash` | `sha256:...` | Detects duplicate receipt uploads and binds original evidence |
| Input | `policy_version` | `expense-policy-2026.1` | Pins policy rules effective on the transaction date |
| Input | `currency_code` · `gross_amount` · `tax_amount` | `KRW\|USD` · Number | Halts auto-completion on FX conversion, partial cancel, or mismatch |
| Output | `cost_center_id` · `duplicate_group_id` | String\|`null` | Proposes cost allocation and groups duplicate candidates |
| Output | `approver_id` · `decision_status` | String · `draft\|clarify\|approved\|rejected` | Blocks sandbox draft confirmation before team and finance approval |
| Output | `idempotency_key` | `exp:{card_txn_id}:v{n}` | Prevents duplicate drafts when retrying failed sandbox writes |

## 5. Control boundary

- AI extracts fields, proposes matches, and flags missing evidence and policy exceptions.
- A case not covered by policy goes to finance review instead of being guessed.
- An accountable person confirms the account, deductibility, and expense eligibility.
- Transaction and document identifiers prevent one receipt or card charge from funding two entries.
- Preserve original evidence, extracted values, human corrections, and final approved values separately.

## 6. P1–P3 practice path

| Stage | Practice | Exit criterion |
|---|---|---|
| P1 | Extract fields and match synthetic receipts | Pass missing, duplicate, cancellation, and foreign-currency tests |
| P2 | Run spender clarification and team and finance approval | Measure correction effort and approval reasons |
| P3 | Create accounting-sandbox drafts | Preserve provenance and test duplicate prevention and recovery |

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic card/receipt cases (≥6 missing receipts, ≥6 amount mismatches or partial cancellations, ≥6 duplicate submissions, and ≥6 foreign-currency or policy-exception cases).
- **False-auto and accuracy thresholds**: `0` auto-confirmed mismatched or missing-evidence charges, `100%` duplicate receipt/transaction detection, `≤2%` false-auto policy pass rate on out-of-policy expenses, and `100%` separation of original evidence, extracted values, human edits, and final approved values.
- **Operating unit cost check**: Calculate `(OCR/model extraction cost + spender clarification and team/finance review labor + rework cost) / (finance-confirmed journal drafts created cleanly in sandbox, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` and defer efficiency judgment when confirmed drafts equal `0`.

## 7. Failure injection and recovery

| Injected failure | What to verify | Recovery |
|---|---|---|
| Receipt and card amounts differ | Block automatic completion | Ask the spender for clarification |
| A cancellation arrives late | Find and update the earlier draft | Cancel before posting or send to finance review |
| The same receipt is submitted twice | Detect document and transaction duplicates | Keep one record and link the duplicate |
| Policy changes | Use version and effective date | Re-evaluate under the policy that applied |
| Sandbox write fails | Avoid creating another draft | Check existing state before retry |

## 8. Deliverables and limits

Planned deliverables are synthetic transactions and receipts, extraction and matching evaluations, a policy-exception queue, approval records, entry drafts, and recovery records.

Expense policy and accounting and tax treatment differ by organization. The case does not prescribe a correct account or deduction rule and makes no claim about close time or expense leakage.

### Operational handoff and runbook criteria

- **Manual fallback**: On OCR/matching failure or policy-update lag, immediately revert to standard manual expense spreadsheets and finance review procedures.
- **Stop triggers**: Pause automated draft generation and notify the finance owner on any duplicate draft creation, outdated policy application, or sudden jump in finance edit rates.
- **Late cancellation and retry recovery**: Cancel pre-posting late cancellations automatically and route post-posting cancellations to finance review; always check `idempotency_key` state before retrying failed sandbox writes.
- **Handoff readiness**: Finance operations staff must update policy versions, resolve duplicate groups, and verify sandbox retry state from the runbook without the builder.

## 9. Reuse decision

Evidence provenance, duplicate prevention, policy versioning, and approval correction history are reuse candidates for tax invoice and vendor onboarding workflows. Share only contracts actually reused in a second finance workflow.

### Related runnable code in this repository

No case-specific expense pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/01-discovery`](../../../labs/01-discovery/README.md): workflow profiling against a rule baseline and Execution Contract validation
- [`labs/03-reliable-automation`](../../../labs/03-reliable-automation/README.md): SQLite idempotent settlement, conflicting duplicate DLQ isolation, and source reconciliation
- [`labs/04-llm-engineering-eval`](../../../labs/04-llm-engineering-eval/README.md): structured field extraction, source-grounding verification, and Golden/Holdout release gates
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): multi-step spender/team/finance approval queue and idempotency-key recovery
