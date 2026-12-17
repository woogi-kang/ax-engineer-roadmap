# Case: From sales evidence to electronic tax invoice and payment reconciliation

<!-- case-boundary:start -->
## Current scope and designed target

| Scope | Write impact | Autonomy | Related P stages |
|---|---|---|---|
| Current public artifact | No external write | A0 | None |
| Designed target | Approved sandbox write | A1-A3 | P1, P2, P3, P4 |

Current values cover only what this repository can reproduce. A current P label identifies a stage with implemented functionality, not completion of all its exit criteria. The designed target is not yet an implemented scope or evidence of organizational outcomes.
<!-- case-boundary:end -->

The published assets are design documentation and metadata. The problem and current workflow below are exercise assumptions; no input set, executable code, execution logs, or acceptance results are published for this case yet. Target flows, evaluations, and deliverables describe work still to implement and verify.

The case-specific P-stage tables supplement the [common project exit criteria](../../projects/README.md). They do not waive P1's minimum evaluation count or independent review, and a P4 plan or readiness document does not establish a passed production pilot.

> Public-case use: The [public case-to-practice table](../../research/public-case-application-map.md) applies K03's separation of generative recommendations and deterministic rules. AI flags omissions and mismatches and drafts the request; only requests that pass tax-rule checks and accountable approval reach issuance.

Electronic tax invoice work does not end when one document is created. Contract, order, acceptance, and accounting state must be checked; an accountable person must approve issuance; and issuance, transmission, and payment results must be reconciled. This case practices that full flow with synthetic data and test systems.

<!-- failure-cases:start -->
> Failure-case check: The [public AX failure and stop cases](../../research/ax-failure-cases.md) do not yet link a record directly to this workflow. Before turning this design into practice, answer the eight questions in the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design).
<!-- failure-cases:end -->

## 1. Case type and current evidence

- Type: workflow
- Domain: finance and procurement
- Current stage: simulation design
- Designed practice path: P1–P4
- Designed external impact: sandbox issuance only after accountable approval

The case does not issue, correct, cancel, or transmit a real tax invoice. Taxability, exemption, document date, correction reason, and filing treatment remain decisions for an accountable tax professional.

## 2. Problem and users

| Item | Description |
|---|---|
| Trigger | Contract billing condition met, delivery or acceptance completed, accounting issuance request |
| Primary users | Sales operations, finance and accounting, tax owner, accounts receivable |
| Owners | Sales and operations own transaction evidence; finance and tax own issuance and accounting; AR owns collection status |
| Common problems | Amount or supply-date mismatch, duplicate issuance, incorrect customer information, missing result, unreconciled payment |
| Failure impact | Incorrect evidence, correction work, inconsistent accounting state, delayed collection |

## 3. Target flow

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Sales ops forwards contracts and acceptance certificates to finance via email/Slack → finance manually cross-checks ERP revenue, business numbers, supply amounts, and tax in Hometax or a provider portal → manually updates ERP issuance status → reconciles monthly bank receipts against receivables in spreadsheets.
- **Core bottlenecks**: Duplicate requests or timeout retries easily trigger duplicate invoices, successful issuances fail to sync back to ERP, and similar-amount payments are mis-matched across receivables, driving correction and cancellation rework.

```text
Collect contract, order, and acceptance evidence
→ check customer, supply date, amounts, tax, and duplicates
→ create an evidence-linked issuance draft
→ obtain finance or tax approval
→ send an issuance request to a provider sandbox
→ reconcile issuance and transmission results with ERP state
→ reconcile bank receipts with receivables
→ route mismatches, missing payments, and partial failures to review
```

## 4. Authoritative information by system

| System | Authoritative information | Boundary |
|---|---|---|
| Contract, order, acceptance | Evidence for the transaction and billing condition | Does not autonomously decide tax treatment |
| ERP or accounting | Sales, receivable, and accounting state | Does not replace the issuance result |
| Provider and result store | Issuance request and actual processing result | A timeout is not proof of failure |
| Bank statement | Payment state | Similar amounts are not automatically the same receivable |
| Slack or email | Approval request and notification | Not authoritative for transaction, issuance, or payment |

Korea's National Tax Service describes electronic tax invoice issuance through Hometax and publishes rules for registered system providers. This case recommends no provider; verify current rules and provider documentation before a real integration. ([NTS business authentication notice](https://s.nts.go.kr/yeoksam/na/ntt/selectNttInfo.do?mi=5913&nttSn=1352014), [NTS system-provider notice](https://s.nts.go.kr/nts/na/ntt/selectNttInfo.do?mi=2205&nttSn=1351085), checked 2026-07-31)

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `transaction_id` · `customer_id` | String | Authoritative contract/acceptance and counterparty IDs |
| Input | `evidence_version` · `source_doc_hash` | `v2` · `sha256:...` | Invalidates prior approval whenever evidence or amount changes |
| Input | `supply_date` · `supply_amount` · `tax_amount` | `YYYY-MM-DD` · Integer | Validates supply date, net amount, and tax consistency |
| Input | `policy_version` | `tax-billing-2026.1` | Pins deterministic tax and billing validation rules |
| Output | `issue_key` (idempotency) · `provider_tx_id` | `inv:{transaction_id}:v{n}` · String | Retrieves existing status instead of re-issuing on duplicate key |
| Output | `approver_id` · `decision_status` | String · `draft\|approved\|issued\|partial_erp_fail\|rejected` | Blocks unapproved issuance and preserves partial-success states |
| Output | `bank_receipt_ref` · `reconciliation_status` | String · `matched\|ambiguous\|unmatched` | Routes ambiguous multi-receivable payments to AR review |

## 5. Execution rules

Every candidate carries `transaction_id`, `customer_id`, `evidence_version`, `supply_date`, `supply_amount`, `tax_amount`, and `issue_key`.

- Reuse of an `issue_key` retrieves the earlier request and result instead of creating a new issuance.
- A changed amount, date, customer, or evidence version invalidates the earlier approval.
- AI may flag missing data and prepare a draft; it does not decide taxability, exemption, or a correction reason.
- Issuance, correction, cancellation, filing, and payment never run without accountable approval.
- Payment matching uses payer, date, reference, and tolerance, not amount alone.

## 6. P1–P4 practice path

| Stage | Practice | Exit criterion |
|---|---|---|
| P1 | Find issuance candidates and errors in synthetic transactions | Pass duplicate, amount, date, and customer evaluations |
| P2 | Show evidence, draft, and before-and-after state | Record edits, rejection reasons, and approval |
| P3 | Integrate provider and ERP sandboxes | Test duplicate requests, timeout, partial failure, and status lookup |
| P4 | Plan a bounded production pilot | Prepare tax-owner approval, manual issuance, stop, and recovery criteria Planning gate only, not a complete P4 pass. |

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic billing and bank-receipt cases (≥6 duplicate requests, ≥6 post-approval amount/evidence mutations, ≥6 provider timeouts or partial ERP writes, and ≥6 ambiguous multi-receivable payments).
- **False-auto and accuracy thresholds**: `0` duplicate issuances, `0` unapproved issuances/corrections/cancellations, `0` retries after timeout without prior state lookup, `0` auto-confirmed ambiguous payment matches, and `0` unlogged partial failures.
- **Operating unit cost check**: Calculate `(extraction/rule/integration cost + finance/tax approval and AR reconciliation labor + partial-failure correction cost) / (invoices issued, synced to ERP, and reconciled without duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when completed reconciled invoices equal `0`.

## 7. Failure injection and recovery

| Injected failure | What to verify | Recovery |
|---|---|---|
| Duplicate transaction arrives | Block a second issuance with `issue_key` | Link the existing request and result |
| Amount changes after approval | Invalidate stale approval | Review the new version |
| Provider response times out | Query actual state before retry | Retry only if no request was processed |
| Issuance succeeds but ERP update fails | Preserve partial success | Create an ERP correction queue from the issuance result |
| One payment resembles several receivables | Stop automatic matching | Route to AR review |

## 8. Deliverables and limits

Planned deliverables are synthetic contract, sales, receivable, and bank data; issuance drafts; approval rules; deduplication tests; and partial-failure recovery records.

This design is not tax advice or a filing procedure. Current law, company tax status, issuance obligations, corrections, retention, and filing treatment require accountable review. No operating outcome has been verified.

### Operational handoff and runbook criteria

- **Manual fallback**: On provider API outage or ERP sync failure, immediately switch to manual Hometax/provider portal issuance and standard AR spreadsheet reconciliation.
- **Stop triggers**: Halt automated issuance immediately and notify finance and tax owners on any duplicate issuance pass-through, stale-approval execution, or unresolved issuance-vs-ERP mismatch backlog.
- **Timeout and partial-failure recovery**: Always look up `issue_key` status at the provider before retrying after a timeout, and close issuance-succeeded/ERP-failed records through the dedicated correction queue.
- **Handoff readiness**: Finance and AR operations staff must execute timeout lookup, partial ERP reconciliation, and ambiguous-payment review from the runbook without the builder.

## 9. Reuse decision

Transaction identifiers, evidence versions, approval invalidation, idempotent issue keys, provider-result lookup, and receivable matching can be tested in other billing workflows. Share only what a second transaction workflow actually reuses.

### Related runnable code in this repository

No case-specific issuance/reconciliation pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable modules:

- [`labs/03-reliable-automation`](../../../labs/03-reliable-automation/README.md): SQLite idempotent settlement pipeline, cutoff-delay holds, conflicting duplicate DLQ isolation, and source reconciliation
- [`labs/07-agents-and-mcp`](../../../labs/07-agents-and-mcp/README.md): read-only query tools, Tool Guard budgets/allowlists, and human handoff
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): approval queue, optimistic version conflict blocking, compensating transactions, and idempotency-key recovery
- [`labs/10-llmops-operations`](../../../labs/10-llmops-operations/README.md): OTLP tracing, explicit-denominator SLI/SLO, and circuit breaker auto-halt
- [`skills/kr-public-api`](../../skills/kr-public-api/SKILL.md): National Tax Service business-registration validation (`kr_nts_biz`) Replay/Live connector
