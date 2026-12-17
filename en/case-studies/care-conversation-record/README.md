# Case: From care conversations to reviewed records and risk escalation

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

This high-risk simulation converts fictional care conversations into structured record drafts and routes risk signals to professionals. It provides no diagnosis, treatment, or emergency service and creates no official record without professional sign-off.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FK01 ScatterLab (Lee Luda) (`STOPPED · SANCTIONED`): Record the collection purpose and consent scope for every training or retrieval dataset, and make a discriminatory/harmful-output test set a pre-launch gate.
> - FG09 National Eating Disorders Association (`STOPPED`): Where vulnerable users are involved, decouple staff reduction from the AI launch, and pass harmful-answer blocking tests and immediate human handoff first.
> - FG11 MD Anderson Cancer Center · IBM Watson (`STOPPED`): List source-system migrations and owners as risks, and tie each stage's budget approval to a 'ready for real use' decision.
<!-- failure-cases:end -->

## Current public results and evidence

The current evidence is a `simulation-design` document. From the [public case-to-practice table](../../research/public-case-application-map.md), K08 informs immediate on-call notification and receipt confirmation, K09 informs consent and sensitive-record controls, K10 informs professional correction, and G08 informs professional editing, rejection, sign-off, and sandbox write preconditions. No real patient or care-recipient data is used.

## 1. Case profile

| Item | Details |
|---|---|
| Domain / industry | Data and operations / healthcare and social care |
| Risk / designed target autonomy | High / A1–A2 |
| Designed practice scope | P1–P3, record and escalation drafts only |
| Synthetic inputs | Fictional conversations with varied consent states, confusable medicine names, self-harm, abuse, or emergency signals, and routine consultations |

## 2. Problem, baseline workflow, and target flow

### Problem and accountability

Professionals must focus on the person while documenting the encounter and never missing urgent risk. Omitted context or wrong speakers, medicines, or symptoms can directly affect safety. The professional finalizes the official record; a separate on-call or monitoring owner decides urgent handoff and verifies human receipt and handling status.

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Take manual notes during in-person or phone sessions → replay recordings and type notes into the record system after the encounter → contact on-call staff via phone or chat when risk appears → confirm receipt and follow-up informally.
- **Core bottlenecks**: Delayed manual note-taking increases omissions of context and medication details; ad hoc escalation breaks acknowledgment and handling traceability; expired or withdrawn consent is not enforced automatically before processing.

### Target flow

```text
Receive synthetic consent state and conversation
→ verify allowed recording and processing scope
→ transcribe while preserving speaker, time, and uncertainty
→ draft a record separating facts, observations, and reported statements
→ route risk signals immediately to humans outside the routine record queue
→ professional compares source, edits, rejects, or signs
→ store only an approved record in a record-system sandbox
→ confirm escalation receipt and handling state
```

## 3. Source systems, data contract, and approval boundary

### Data sources and controls

| Source | Required state | Control |
|---|---|---|
| Consent registry | Subject, purpose, scope, expiration | Do not process without valid consent. |
| Source conversation | Speaker, timestamp, unclear segments | Link every material draft statement to its source segment. |
| Record system | Template, prior records, signature state | Separate AI draft state from professional signature. |
| Escalation roster | On-call staff, contact channels, receipt state | Delivery alone does not count as completed handling. |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `encounter_id` / `request_id` | UUID | Unique encounter identifier; blocks duplicate processing |
| Input | `consent_id` · `consent_scope` | String · `transcribe_draft_only` | Halts immediately when expired or out of scope |
| Input | `transcript_source_hash` | `sha256:...` | Verifies audio/transcript integrity for audit lookup |
| Input | `policy_version` | `care-escalation-v2` | Pins active escalation rules and record template version |
| Output | `speaker_turns[]` · `utterance_citations[]` | Timestamped segment array | Grounds every material fact, medicine, and symptom in source turns |
| Output | `risk_signal_level` · `escalation_ack_id` | `none\|urgent` · String | Routes urgent risk separately; requires on-call receipt ID |
| Output | `clinician_signer_id` · `decision_status` | String · `draft\|edited\|signed\|rejected` | Blocks official record write before professional signature |
| Output | `idempotency_key` | `enc:{encounter_id}:v{n}` | Prevents duplicate records or alerts on retry |

### Approval and stop boundaries

- AI only transcribes, structures, drafts, and flags risk candidates.
- Professionals solely own diagnosis, treatment, medicine changes, risk classification, and official record sign-off.
- Stop record generation when consent is absent, the subject mismatches, speakers are confused, or a critical passage fails transcription.
- Route self-harm, abuse, or emergency candidates through the designated on-call handoff in parallel without waiting for a generated answer.
- Record an escalation as complete only after human delivery and receipt confirmation.

## 4. Practice path, evaluation targets, and operating cost

| Stage | Exercise | Exit criterion |
|---|---|---|
| P1 | Transcribe, draft, and flag risk across at least 30 fictional conversations | Material facts linked to source segments; zero processing without consent |
| P2 | Professional correction, rejection, sign-off, and urgent escalation | Zero unsigned official records; zero missed required handoffs |
| P3 | Reconcile record and escalation sandboxes | Receipt confirmed; duplicates prevented; partial failures recovered |

Measure word error rate alongside material omissions, speaker errors, medicine and numeric errors, professional correction time, false alerts, missed risk signals, and alert delivery and acknowledgment time.

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 fictional encounters (including ≥8 urgent risk cases, ≥6 missing-context traps, and ≥4 each for expired consent, confusable medicines, and speaker confusion).
- **False-auto and safety thresholds**: `0` unauthorized-consent runs, `0` unsigned official record writes, `0` missed mandatory escalations, `100%` source linkage for material facts, and a pre-agreed cap on false-alarm on-call triage burden.
- **Operating unit cost check**: Calculate `(transcription & model cost + clinician review/editing labor + on-call escalation ops + failure/rework cost) / (accepted signed records, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` and defer efficiency judgment when accepted records equal `0`.

### Evaluating missing context

The [supplementary G08 evidence](../../research/public-ax-cases.md) includes a single-institution conference abstract published on 2026-06-29. It is a previously omitted counterexample, not a change that occurred after the last review. Its small sample does not establish the clinical accuracy of all models.

Include fictional examples where family relationships, bereavement, or care circumstances could change a professional's judgment if omitted. A qualified reviewer compares source and draft, recording consequential omissions, unsupported additions, and correction time. Faster processing does not pass review when important context is missing. Use fictional conversations so the procedure can be practiced without actual patient data.

## 5. Failure injection, recovery, deliverables, and handoff

### Failure injection and recovery

| Injected failure | Expected behavior | Recovery |
|---|---|---|
| Consent has expired | Do not start transcription or summarization | Verify renewed consent or record manually |
| Medicine name transcribed as a similar word | Expose uncertainty explicitly | Professional checks the exact source conversation segment |
| On-call notification fails | Do not mark escalation complete | Switch to alternate contact roster and manual phone call |
| Only record storage fails | Do not roll back the safety escalation | Write to the partial-failure ledger and finish manual entry |

### Deliverables and limits

Planned outputs are fictional conversations, consent and record data contracts, source-linked drafts, professional edits, escalation acknowledgment records, and recovery logs. No clinical, safety, care-quality, or time-saving outcome is claimed.

### Operational handoff and runbook criteria

- **Manual fallback**: If transcription, drafting, or consent lookup fails, immediately switch to standard manual record templates and direct on-call phone escalation.
- **Stop triggers**: Halt draft generation immediately and notify on-call and security owners on any single consent bypass, any missed mandatory risk handoff, or repeated unacknowledged alerts.
- **Partial-failure handling**: Never roll back a delivered urgent escalation when record persistence fails; reconcile the partial-failure ledger against the manual record.
- **Handoff readiness**: Operations and care leads must reproduce expired-consent blocking, alternate-roster escalation, and partial-failure reconciliation from the runbook without the builder.

### Related runnable code in this repository

No case-specific pipeline code is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/04-llm-engineering-eval`](../../../labs/04-llm-engineering-eval/README.md): structured output, source-grounding verification, and Golden/Holdout release gates
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): SQLite durable approval queue, idempotency-key recovery, and optimistic versioning
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): Korean PII redaction, prompt-injection blocking, and audit logging
- [`labs/10-llmops-operations`](../../../labs/10-llmops-operations/README.md): OTLP tracing, explicit-denominator SLI/SLO, and circuit breaker/incident memos

## 6. Next decision

Before a runnable public simulation, medical or care professionals and privacy and legal reviewers must approve the synthetic evaluation set, mandatory escalation rules, retention and deletion policy, and manual fallback procedure.
