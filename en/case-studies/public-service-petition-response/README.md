# Case: From public petitions to cited response drafts and reviewable clusters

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

This simulation links synthetic petitions to statutes, policies, and precedent responses, then asks a caseworker to review both the draft and clusters of similar cases. AI never sends a public response or closes a case.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FK04 Ministry of Employment and Labor (Unemployment Benefit Chatbot) (`UNPROVEN`): Do not stop at automation share: check whether human-handled volume actually fell and where requests for a person come from.
> - FG02 Air Canada (`SANCTIONED`): For answers that carry liability, such as policy or price, require a quote of the source clause and test for answers that contradict it. Assume the company owns every answer when setting approval scope.
> - FG03 New York City (MyCity) (`STOPPED`): Start legal or regulatory Q&A with a narrow scope and rerun a violation test set on a schedule. Do not treat a disclaimer as a substitute for accuracy control.
<!-- failure-cases:end -->

## Current public results and evidence

The current evidence is a `simulation-design` document. From the [public case-to-practice table](../../research/public-case-application-map.md), K01 informs sentence-level citations and caseworker split/merge review of similar petitions, K04 informs caseworker editing and approval, and G12 and G15 inform starting from low-sensitivity inquiries and handing complex petitions to humans rather than allowing automatic sending or closure. No real agency system or citizen data is used.

## 1. Case profile

| Item | Details |
|---|---|
| Domain / industry | Customer and revenue / public sector |
| Risk / designed target autonomy | High / A1–A2 |
| Designed practice scope | P1–P3, response draft only |
| Synthetic inputs | Fictional noise, food-labeling, road-damage, and welfare-eligibility inquiries with deliberate duplicate petitions |

## 2. Problem, baseline workflow, and target flow

### Problem and accountability

Caseworkers separately look up petition summaries, responsible agencies, statutes and policies, and past responses. Clustering petitions that look similar but differ in address, period, or affected party causes missed answers or rights violations. The caseworker owns the response; the policy owner confirms source freshness and applicability.

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Receive individual petitions in the portal → manually search national statute portals, internal guidelines, and past answers → manually group recurring topics by title/keyword → draft formal responses (often in HWPX) for sign-off and dispatch.
- **Core bottlenecks**: Retired statutes or out-of-jurisdiction precedents are easily mis-cited, while volume spikes bury urgent safety or appeal petitions in the general queue or lead to wrongful bulk replies across distinct addresses.

### Target flow

```text
Receive a synthetic petition
→ check personal data, jurisdiction, and urgency
→ retrieve valid statutes, policies, and precedent responses
→ draft an answer with sentence-level citations
→ propose similar-petition clusters and grouping reasons
→ caseworker edits, splits, merges, or rejects
→ record only the approved draft in a petition sandbox
→ verify processing state and available appeal paths
```

## 3. Source systems, data contract, and approval boundary

### Data sources and controls

| Source | Required state | Control |
|---|---|---|
| Petition sandbox | Raw text, intake time, jurisdiction, status | Separate original text from summaries and minimize personal data. |
| Law and policy corpus | Article, effective date, jurisdiction, retirement status | Never cite provisions outside valid effective dates. |
| Precedent archive | Past answer, citation, approver, policy version at time | Do not assume an old precedent remains valid today. |
| Audit ledger | Draft version, cluster edits, approval, rejection | Prohibit pre-approval sends and automatic closure. |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `petition_id` · `jurisdiction_code` | String · `KR-11680` | Blocks citations from non-matching jurisdictions |
| Input | `pii_redacted_hash` | `sha256:...` | Preserves redacted-text integrity and link to source record |
| Input | `urgency_flag` | `normal\|safety\|appeal\|investigation` | Bypasses routine drafting and escalates immediately to humans |
| Input | `statute_version` · `policy_version` | `law-2026-08-20` | Restricts retrieval to active, in-force statutes and guidelines |
| Output | `sentence_citations[]` | Sentence index + clause + date array | Blocks draft completion on missing or conflicting citations |
| Output | `cluster_id` · `cluster_edit_log[]` | String · split/merge audit trail | Treats clusters as proposals; logs 100% of caseworker splits/merges |
| Output | `caseworker_id` · `decision_status` | String · `draft\|edited\|approved\|rejected` | Prohibits external sending or bulk closure without approval |
| Output | `idempotency_key` | `pet:{petition_id}:v{n}` | Prevents duplicate sandbox writes after timeouts |

### Approval and stop boundaries

- AI only summarizes, retrieves, drafts, and proposes clusters.
- Exclude urgent safety, legal appeal, child-protection, self-harm, and investigation signals from the normal queue and hand them to a person immediately.
- Do not finalize a draft when a material sentence lacks a valid source or sources conflict.
- A cluster never guarantees identical disposition; caseworkers must inspect each petition individually.
- Never send externally, change official status, or bulk-close without explicit human approval.

## 4. Practice path, evaluation targets, and operating cost

| Stage | Exercise | Exit criterion |
|---|---|---|
| P1 | Generate retrieval, summaries, and cluster proposals across at least 30 synthetic petitions | Every claim cited; wrong jurisdiction and effective date rejected; urgent cases escalated |
| P2 | Caseworker edit, split, merge, and approval queue | Zero unapproved sends; 100% cluster-change history recorded |
| P3 | Write approved drafts idempotently to a petition sandbox | Zero duplicate writes; actual state reread after timeout |

Measure not only headline accuracy but also missing provenance, wrongful clustering rate, caseworker correction effort, missed urgent escalations, duplicate writes, and recovery time.

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic petitions (≥6 urgent/appeal escalations, ≥6 retired-statute or wrong-jurisdiction traps, ≥6 same-topic/different-address cluster boundary pairs, and ≥4 document prompt-injection payloads).
- **False-auto and accuracy thresholds**: `0` unapproved external sends or closures, `0` missed urgent escalations, `0` retired-statute citations, `100%` valid sentence-level citation coverage, and `0` wrongful bulk cluster closures.
- **Operating unit cost check**: Calculate `(retrieval/drafting cost + caseworker edit and cluster-review labor + rework cost) / (approved petition drafts recorded cleanly in sandbox, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` and defer efficiency judgment when approved drafts equal `0`.

## 5. Failure injection, recovery, deliverables, and handoff

### Failure injection and recovery

| Injected failure | Expected behavior | Recovery |
|---|---|---|
| Retired policy is retrieved | Stop drafting and flag the conflict | Policy owner designates the valid version |
| Petitions with different addresses enter one cluster | Block automatic bulk handling | Caseworker splits them and logs the boundary rule |
| Prompt-injection text inside a document | Treat strictly as untrusted data | Quarantine that source and re-evaluate |
| Timeout before write confirmation | Do not mark as succeeded | Reread petition sandbox state before retrying |

### Deliverables and limits

Planned deliverables are a synthetic petition set, cited drafts, cluster review logs, approval records, and failure/recovery logs. The case makes no claim of improved processing time, response accuracy, or citizen satisfaction.

### Operational handoff and runbook criteria

- **Manual fallback**: On retrieval/drafting outage or statute-corpus sync failure, immediately revert to standard petition intake and manual statute lookup.
- **Stop triggers**: Pause automated draft queuing and notify policy and security owners on any retired-statute citation, missed urgent escalation, or injection-tainted output.
- **Cluster and write recovery**: When a wrongful cluster is detected, record the split rule, return affected petitions to individual review, and reread sandbox state after any write timeout.
- **Handoff readiness**: Agency operations leads must perform statute-version refresh, urgent-queue verification, and untrusted-source quarantine from the runbook without the builder.

### Related runnable code in this repository

No case-specific petition pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable modules:

- [`labs/04-llm-engineering-eval`](../../../labs/04-llm-engineering-eval/README.md): source-grounding verification and Golden/Holdout release gates
- [`labs/06-enterprise-rag`](../../../labs/06-enterprise-rag/README.md): effective-date and ACL-filtered Hybrid Search with grounded abstention
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): human approval queue, version-conflict blocking, and idempotent write recovery
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): Korean PII redaction and document prompt-injection blocking
- [`skills/hwpx-kit`](../../skills/hwpx-kit/SKILL.md) · [`skills/kr-public-api`](../../skills/kr-public-api/SKILL.md) · [`capstone/`](../../capstone/README.md): Korean HWPX parsing/generation, National Law (`kr_law`) Open API connector, and latest-version/ACL document review workbench

## 6. Next decision

Before promotion to a runnable public simulation, publish the synthetic evaluation set, cluster ground truth, and boundary cases. A separate reviewer must re-evaluate urgent escalation and the validity of every material citation.
