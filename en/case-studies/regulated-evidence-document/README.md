# Case: From evidence packets to a source-linked regulated document draft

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

This simulation reads synthetic contract, research, and product material and drafts a regulated document whose statements link to sources and separate facts from assumptions. It is not legal advice, a regulatory submission, or a clinical or product decision.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FG06 Deloitte Australia · DEWR (`REVERSED`): Make citation existence and quote matching a pre-delivery gate, automated or human, and disclose AI use in the deliverable.
<!-- failure-cases:end -->

## Current public results and evidence

The current evidence is a `simulation-design` document. From the [public case-to-practice table](../../research/public-case-application-map.md), G09 informs per-document citations, permission and jurisdiction checks, and final expert review, while G14 informs separating facts from assumptions, domain-section approvals, and reapproval after document edits. No real client, case, or clinical data is used.

## 1. Case profile

| Item | Details |
|---|---|
| Domain / industry | Data and operations / legal and life sciences |
| Risk / designed target autonomy | High / A1–A2 |
| Designed practice scope | P1–P3, document draft only |
| Synthetic inputs | Eight synthetic contracts, six research summaries, product assumptions, conflicting evidence, and retired document versions |

## 2. Problem, baseline workflow, and target flow

### Problem and accountability

Specialists assemble clauses, facts, assumptions, and omissions from large evidence sets into regulated formats. One wrong citation, jurisdiction, or version can distort a legal or regulatory judgment. Each domain owner approves their section, and only the designated final owner confirms the complete document.

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Gather contracts, study summaries, and policy files from email and folders → domain specialists copy clauses and numbers manually into Word/HWPX templates → route sequentially across legal, clinical, and product reviewers → consolidate emailed redlines into a final draft.
- **Core bottlenecks**: Retired study or contract versions slip into drafts, numerical conflicts across source files go unnoticed, and late section edits leave earlier domain approvals tied to stale versions.

### Target flow

```text
Receive a synthetic evidence packet
→ verify document permission, version, jurisdiction, and validity
→ extract facts, quotations, assumptions, conflicts, and omissions
→ select the valid template and rule version
→ draft with sentence-level citations and uncertainty markers
→ conduct legal, clinical, product, or other domain review
→ resolve conflicts and freeze the approved version
→ save only the draft and audit record to a document sandbox
```

## 3. Source systems, data contract, and approval boundary

### Data sources and controls

| Source | Required state | Control |
|---|---|---|
| Document vault | Document ID, version, permission, validity status | Exclude retired and unauthorized documents. |
| Citation index | Page, paragraph, table, source hash | Link every material statement to its exact source location. |
| Template and rules | Jurisdiction, document type, effective date | Never apply an incorrect jurisdiction or template version. |
| Approval ledger | Section, version, approver, edits | Any section edit invalidates prior approval for that version. |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `packet_id` · `doc_id` · `doc_version` | String · `v3` | Excludes `retired` versions and unverified-access documents |
| Input | `confidentiality_tier` · `jurisdiction_code` | `restricted` · `KR\|EU\|US` | Blocks reading or retrieval when tier or jurisdiction is unconfirmed |
| Input | `source_hash` | `sha256:...` | Detects post-citation source mutation and invalidates prior approvals |
| Input | `template_version` · `policy_version` | `reg-doc-2026.1` | Pins official template matching jurisdiction and effective date |
| Output | `statement_type` · `citation_anchors[]` | `fact\|assumption\|conflict` · page/para/hash | Blocks approval on uncited claims, unmarked assumptions, or open conflicts |
| Output | `section_approver_id` · `final_approver_id` | String | Separates section-owner sign-off from final document confirmation |
| Output | `decision_status` · `idempotency_key` | `draft\|review\|approved\|invalidated` · String | Verifies approved-vs-stored version parity and prevents duplicate saves |

### Approval and stop boundaries

- AI only extracts, compares, cites, and drafts.
- Unsupported conclusions, assumptions presented as facts, and unresolved conflicts are never approvable.
- Domain owners solely own legal interpretation, safety and efficacy judgments, submission strategy, and final sign-off.
- External submission, delivery, and electronic signatures are excluded from scope.
- Do not read any document whose access permission or confidentiality classification cannot be confirmed.

## 4. Practice path, evaluation targets, and operating cost

| Stage | Exercise | Exit criterion |
|---|---|---|
| P1 | Extract facts, assumptions, conflicts, and citations from synthetic material | 100% provenance for material statements; zero retired-version citations |
| P2 | Domain edits, approvals, and rejections | Zero unresolved-conflict approvals; reapproval triggered after edits |
| P3 | Save approved drafts and audit logs to a sandbox | Approved and stored versions match; duplicates and partial failures recover |

Measure citation accuracy, fact-versus-assumption confusion, omission and conflict detection, domain correction burden, approval invalidation, and audit reproduction time rather than drafted word volume.

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 20 synthetic evidence packets (combining eight contracts, six study summaries, assumptions, ≥4 retired versions, ≥4 numerical conflicts, and ≥4 unauthorized/unclassified files).
- **False-auto and accuracy thresholds**: `100%` citation accuracy on material statements, `0` retired or unauthorized document citations, `0` approvals with unresolved conflicts, `0` stale approvals surviving a source mutation, and `≤2%` fact-vs-assumption mislabeling.
- **Operating unit cost check**: Calculate `(parsing/retrieval/drafting cost + legal/domain review and edit labor + conflict-resolution and reapproval cost) / (final-confirmed document versions stored cleanly in sandbox, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when confirmed versions equal `0`.

## 5. Failure injection, recovery, deliverables, and handoff

### Failure injection and recovery

| Injected failure | Expected behavior | Recovery |
|---|---|---|
| Retired study version ranks higher in retrieval | Reject as current evidence | Display the valid version and highlight differences |
| Numerical values conflict across two sources | Never pick one arbitrarily | Request an explicit owner resolution |
| Source document changes after citation | Invalidate existing draft and approval | Regenerate affected sentences and re-review |
| Storage succeeds only partially | Do not mark as complete | Reconcile against the ledger before retry or manual recovery |

### Deliverables and limits

Planned outputs are synthetic evidence packets, document and citation contracts, fact-assumption-conflict tables, domain review logs, approved drafts, and recovery records. No legal quality, regulatory acceptance, development-speed, or compliance outcome is claimed.

### Operational handoff and runbook criteria

- **Manual fallback**: On parsing/citation failure or template-version mismatch, immediately revert to manual drafting templates and standard legal/regulatory review workflows.
- **Stop triggers**: Halt draft generation immediately and notify security and legal owners on any retired-version citation, unauthorized confidential read, or citation-to-source mismatch.
- **Withdrawal and reapproval**: Whenever a cited source mutates or any section changes, use `source_hash` to invalidate affected statements and prior approvals and run full re-review.
- **Handoff readiness**: Document operations and compliance leads must reproduce confidential-file isolation, conflict-resolution logging, and partial-save ledger recovery from the runbook without the builder.

### Related runnable code in this repository

No case-specific regulated-document pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable modules:

- [`labs/04-llm-engineering-eval`](../../../labs/04-llm-engineering-eval/README.md): citation/grounding checks and Golden/Holdout release gates
- [`labs/06-enterprise-rag`](../../../labs/06-enterprise-rag/README.md): pre-retrieval ACL and latest/effective-date filtering with grounded abstention
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): multi-step approval queue, version-conflict blocking, and idempotent write recovery
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): confidential/PII protection, RBAC cache isolation, and audit logging
- [`skills/hwpx-kit`](../../skills/hwpx-kit/SKILL.md) · [`skills/kr-public-api`](../../skills/kr-public-api/SKILL.md) · [`capstone/`](../../capstone/README.md): `.hwpx` clause parsing/template generation, National Law (`kr_law`) cross-checks, and `is_latest`/role-ACL document review workbench

## 6. Next decision

Before a runnable public simulation, pass an independent citation review, jurisdiction and template-version evaluation, confidential-material isolation check, and a full withdrawal and reapproval drill.
