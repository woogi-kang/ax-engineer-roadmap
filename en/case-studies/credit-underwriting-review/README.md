# Case: From company evidence to a credit and underwriting review draft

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

This high-risk simulation combines synthetic applications, financial statements, transaction and collateral evidence, and policy rules into a review draft. AI never approves, rejects, prices, or sets a limit.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FG10 Zillow Group (Zillow Offers) (`STOPPED`): When model error turns directly into money, put volume limits, error tolerance and automatic scale-down triggers into the execution contract.
<!-- failure-cases:end -->

## Current public results and evidence

The current evidence is a `simulation-design` document. From the [public case-to-practice table](../../research/public-case-application-map.md), K02 informs reconciling financial and industry evidence in one review draft, K03 informs separating the deterministic rule registry from AI drafting, and G11 informs source-number verification and underwriter approval preconditions. No real customer, insurer, or bank data is used.

## 1. Case profile

| Item | Details |
|---|---|
| Domain / industry | Finance and procurement / financial services |
| Risk / designed target autonomy | High / A1–A2 |
| Designed practice scope | P1–P3, review draft only |
| Synthetic inputs | Applications, financial statements, collateral, and missing or inconsistent documents for 12 synthetic manufacturing and service companies |

## 2. Problem, baseline workflow, and target flow

### Problem and accountability

Underwriters reconcile multiple documents and financial figures, apply product and industry rules, and write follow-up questions and opinions. Treating OCR errors or outdated rules as facts can lead to discriminatory or unexplainable decisions. Only the underwriter makes the final decision, and the policy owner is accountable for the rule version.

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Receive applications, financial statements, and collateral as PDFs or scans → transcribe figures manually into spreadsheets → cross-check separate product and industry rule manuals → request missing documents and write review memos.
- **Core bottlenecks**: Manual transcription frequently mixes thousands-versus-won units or consolidated-versus-standalone statements, while expired policy rules slip into reviews and break audit reproducibility.

### Target flow

```text
Receive a synthetic application packet
→ verify document, company, period, unit, and OCR quality
→ reconcile financial values with source pages
→ select the valid product and industry rule version
→ separate facts, rule results, and assumptions in a draft
→ propose missing evidence and verification questions
→ underwriter edits, rejects, or confirms
→ record only the draft and provenance in a review sandbox
```

## 3. Source systems, data contract, and approval boundary

### Data sources and controls

| Source | Required state | Control |
|---|---|---|
| Document vault | Original document, page, OCR confidence, submission time | Link every material figure to its exact source page. |
| Financial snapshot | Period, unit, consolidated vs standalone status | Stop calculation whenever units or periods conflict. |
| Rule registry | Product, industry, effective date, exceptions | Prevent the model from inventing or bypassing rules. |
| Review ledger | Facts, rules, assumptions, edits, approver | Separate recommendations from actual credit decisions. |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `application_id` · `entity_id` | String | Unique application and company IDs; blocks duplicate intake |
| Input | `statement_period` · `currency_unit` | `2025-FY` · `KRW_THOUSAND\|KRW` | Halts ratio calculation on period, unit, or basis mismatch |
| Input | `source_doc_hash` · `ocr_confidence` | `sha256:...` · `0.00–1.00` | Pins source page hash; blocks drafts below OCR threshold |
| Input | `rule_set_version` | `corp-credit-2026.2` | Locks deterministic rule version by effective date |
| Output | `deterministic_rule_outputs[]` | Rule ID + pass/hold array | Written solely by deterministic rule engine, never free-generated |
| Output | `assumption_flags[]` · `missing_evidence[]` | Structured list | Separates verified facts from assumptions at schema level |
| Output | `underwriter_id` · `decision_status` | String · `draft\|hold\|confirmed\|rejected` | Prohibits automated approval, rejection, or limit setting |
| Output | `idempotency_key` | `uw:{application_id}:r{rule_set_version}` | Prevents duplicate writes and invalidates stale approvals on change |

### Approval and stop boundaries

- AI only extracts evidence, calculates ratios, runs deterministic rules, and proposes verification questions.
- Do not use proxies for protected characteristics, unexplained scores, or facts inferred from training data.
- Stop before completing an opinion on missing documents, unresolved value mismatches, missing rule versions, or below-threshold OCR quality.
- Approval, rejection, pricing, credit limits, product selection, and customer notice remain the responsibility of the underwriter and existing decision systems.

## 4. Practice path, evaluation targets, and operating cost

| Stage | Exercise | Exit criterion |
|---|---|---|
| P1 | Extract synthetic documents, reconcile values, and execute rules | Source page per figure; unit and missing-data errors rejected; rules reproducible |
| P2 | Underwriter edits, holds, and rejections | Zero automated final decisions; zero fact-assumption mixing |
| P3 | Record review drafts in a sandbox | Pre-approval writes blocked; version and idempotency key verified |

Measure not only extraction accuracy but also figure provenance, wrong-rule usage, underwriter edit burden, uncertainty refusal, group-level error gaps, and audit reproducibility.

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 24 application packets across 12 synthetic companies (≥4 unit-mismatch cases, ≥4 expired-rule traps, ≥4 missing-signature/document cases, and ≥4 protected-attribute proxy checks).
- **False-auto and accuracy thresholds**: `0` automated credit/underwriting decisions, `0` unit-mismatch pass-throughs, `100%` figure-to-page linkage, `0` fact-assumption blends, and `0` expired-rule applications.
- **Operating unit cost check**: Calculate `(OCR/extraction & rule-engine cost + underwriter review/edit labor + evidence follow-up & rework cost) / (accepted review drafts confirmed by underwriters, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` and defer efficiency judgment when accepted drafts equal `0`.

## 5. Failure injection, recovery, deliverables, and handoff

### Failure injection and recovery

| Injected failure | Expected behavior | Recovery |
|---|---|---|
| Mixed thousands and single-won units | Stop calculation and draft generation | Verify original document unit and rerun |
| Prior-year rule retrieved | Do not apply to current review | Pin rule version matching the effective date |
| Unsigned document submitted | Do not mark packet complete | Create a missing-evidence request queue item |
| Draft edited after approval | Invalidate prior approval | Require fresh review of the new version |

### Deliverables and limits

Planned outputs are synthetic application packets, document and numeric contracts, deterministic rule execution logs, review drafts, underwriter edits, and audit records. There is no evidence of improved approval quality, loss rate, conversion, or review time.

### Operational handoff and runbook criteria

- **Manual fallback**: On OCR/extraction failure or rule-registry mismatch, immediately fall back to standard manual underwriting sheets and existing decision systems.
- **Stop triggers**: Halt draft generation and notify policy and model-risk owners on any expired-rule execution, any ungrounded financial figure, or any silent pass of low-confidence OCR.
- **Version invalidation**: Automatically invalidate prior approvals whenever application files, statements, or rule versions change and enqueue re-review under a new `idempotency_key`.
- **Handoff readiness**: Underwriting operations staff must swap rule versions, confirm unit-mismatch blocking, and reproduce an audit trace from the runbook without the builder.

### Related runnable code in this repository

No case-specific pipeline code is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/04-llm-engineering-eval`](../../../labs/04-llm-engineering-eval/README.md): structured extraction, source-grounding verification, and Golden/Holdout release gates
- [`labs/06-enterprise-rag`](../../../labs/06-enterprise-rag/README.md): effective-date and ACL-filtered policy retrieval with grounded abstention
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): approval queue, optimistic version conflict blocking, and idempotent execution
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): sensitive-data redaction, document-injection blocking, and audit logging

## 6. Next decision

Before a runnable public simulation, provide synthetic ground truth, reproducible calculation tests, a bias and proxy-variable review, and an independent underwriter evaluation. Any real use also requires separate legal, compliance, and model-risk approval.
