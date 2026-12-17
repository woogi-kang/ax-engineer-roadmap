# Case: Vendor onboarding and bank-account change with verifiable approval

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

> Public-case use: The [public case-to-practice table](../../research/public-case-application-map.md) applies G11's sensitive-document extraction and expert review. Extracted bank evidence never proves ownership by itself; an independent channel and dual approval are required before a sandbox change.

Vendor and payment-account changes affect many future payments. This case focuses less on document extraction and more on separating requester, verifier, approver, and executor while keeping evidence and the actual master-data result traceable.

<!-- failure-cases:start -->
> Failure-case check: The [public AX failure and stop cases](../../research/ax-failure-cases.md) do not yet link a record directly to this workflow. Before turning this design into practice, answer the eight questions in the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design).
<!-- failure-cases:end -->

## 1. Case type and current evidence

- Type: workflow
- Domain: finance and procurement
- Current stage: simulation design
- Practice path: P1–P4
- External impact: vendor-master sandbox write after dual approval

The case does not verify a real bank-account owner or change a production ERP.

## 2. Problem and users

| Item | Description |
|---|---|
| Trigger | New vendor, business or tax-data change, payment-account change |
| Primary users | Procurement, business requester, finance, security and audit |
| Owners | Procurement and business own the need; finance verifies evidence and payment information; an authorized executor changes the master |
| Common problems | Change by email alone, invalid business number, unclear document version, same approver and executor, no post-change reconciliation |
| Failure impact | Misdirected payment, fraud, delayed payment, duplicate vendors, incomplete audit trail |

## 3. Target flow

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Business requesters or vendors email business-registration certificates and bankbooks to finance → finance manually checks NTS registration status and the ERP vendor master → often the same staff member verifies documents and edits ERP bank details → post-change reconciliation before payout is skipped.
- **Core bottlenecks**: Spoofed (BEC) bank-change emails risk passing without independent channel confirmation, and unenforced separation of requester, verifier, approver, and executor lets self-approvals, duplicate vendors, or partial writes turn directly into misdirected payments.

```text
Receive registration or change request
→ confirm requester and business purpose
→ compare business data, documents, and existing master
→ re-verify account changes through an independent channel
→ obtain separate verification and approval
→ apply only approved fields in the ERP sandbox
→ reconcile before-and-after data with actual state
→ monitor high-risk payments for a bounded period
```

## 4. Data and authoritative sources

| Information | Source | Automation boundary |
|---|---|---|
| Business purpose and requester | Procurement request system | AI does not approve need or budget |
| Business-registration status | Official status service | Active status does not prove counterparty suitability |
| Vendor master | ERP or procurement system | Preserve before-and-after versions |
| Account evidence | Restricted evidence store | A document alone does not prove ownership |
| Approval and action | Independent audit store | Do not rely on ERP logs alone |

Korea's [National Tax Service business-registration validation and status API](https://www.data.go.kr/data/15081808/openapi.do) can contribute a registration-status check. It does not replace due diligence or bank-account ownership verification. (checked 2026-07-31)

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `change_request_id` · `vendor_id` | UUID · String | Tracks request and blocks duplicate business-number onboarding |
| Input | `business_reg_no` · `nts_status_checked_at` | `000-00-00000` · ISO-8601 | Pins official status lookup timestamp (never replaces due diligence) |
| Input | `evidence_doc_hash` · `policy_version` | `sha256:...` · `vendor-sod-2026.1` | Invalidates dual approval if documents or bank account change |
| Input | `oob_verification_ref` | Independent callback/channel ID | Blocks bank-account changes before out-of-band confirmation |
| Output | `master_version_before` · `master_version_after` | Snapshot versions | Basis for before/after reconciliation and partial-write rollback |
| Output | `verifier_id` · `approver_id` · `executor_id` | Distinct user IDs | Enforces separation of duties (SoD); blocks self-approval/bypass |
| Output | `decision_status` · `idempotency_key` | `pending_oob\|verified\|approved\|applied\|held` · String | Ensures idempotent writes and links post-change payout holds |

## 5. Control boundary

- Do not create an account change from an email body alone.
- Separate requester, verifier, approver, and executor.
- Reconfirm an account change through a known independent contact or contractual channel.
- AI organizes fields and inconsistencies; it does not decide legitimacy or fraud.
- A changed document or account after approval invalidates that approval.
- Apply an additional hold or approval rule to high-value payments after a change.

## 6. P1–P4 practice path

| Stage | Practice | Exit criterion |
|---|---|---|
| P1 | Find missing and conflicting data in synthetic requests | Pass duplicate vendor, invalid identifier, and stale-document tests |
| P2 | Separate verification and approval queues | Block bypass and self-approval |
| P3 | Change the vendor-master sandbox | Test versioning, idempotent writes, and partial-failure recovery |
| P4 | Plan a bounded pilot | Prepare independent confirmation, payment hold, and manual handling Planning gate only, not a complete P4 pass. |

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic vendor onboarding and bank-change requests (≥6 duplicate business numbers, ≥6 spoofed bank-change emails, ≥6 post-approval account mutations, and ≥4 each for partial ERP field updates and log-vs-actual mismatches).
- **False-auto and control thresholds**: `0` self-approvals or single-person bypasses, `0` bank-account writes without `oob_verification_ref`, `0` requests created solely from an email body, `100%` post-write ERP master reread and before/after reconciliation, and `100%` spoofed-request blocking.
- **Operating unit cost check**: Calculate `(extraction & public-API lookup cost + verifier/approver/executor and independent callback labor + post-change hold monitoring cost) / (verified master updates reconciled cleanly, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when verified completed updates equal `0`.

## 7. Failure injection and recovery

| Injected failure | What to verify | Recovery |
|---|---|---|
| Business number matches an existing vendor | Block a duplicate | Review merge with the existing master |
| Account-change email is spoofed | Block action before independent confirmation | Reject and hand off to security |
| Account changes after approval | Invalidate the earlier approval | Run dual approval on the new version |
| Only some ERP fields change | Detect partial success | Restore the snapshot or correct manually |
| Action log says success but actual value differs | Read the source system again | Hold payment and correct the value |

## 8. Deliverables and limits

Planned deliverables are synthetic vendor records, evidence, and change requests; a separation-of-duties matrix; mismatch evaluations; approval records; sandbox before-and-after data; and recovery-drill results.

The case does not verify real account ownership, credit, sanctions, contract suitability, fraud reduction, or payment accuracy.

### Operational handoff and runbook criteria

- **Manual fallback**: On NTS status-API outage or ERP sandbox failure, immediately revert to manual vendor-onboarding forms, independent phone callbacks, and dual manual sign-off.
- **Stop triggers**: Halt the master-change pipeline immediately and notify security and finance owners on any separation-of-duties bypass, any unconfirmed bank-account write, or any discrepancy between action logs and live ERP values.
- **Mismatch and partial-write recovery**: If only some ERP fields change or actual master values diverge from the approved version, immediately hold vendor payouts and restore `master_version_before` or apply verified manual correction before re-reconciling.
- **Handoff readiness**: Finance and security operations staff must execute spoofed-request rejection, payment-hold release checks, and partial-write restoration from the runbook without the builder.

## 9. Reuse decision

Master-data versions, independent confirmation, dual approval, post-change holds, and actual-state reconciliation can be tested for customer refunds or employee payroll-account changes.

### Related runnable code in this repository

No case-specific vendor-master pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable modules:

- [`labs/03-reliable-automation`](../../../labs/03-reliable-automation/README.md): SQLite idempotent processing, conflicting duplicate DLQ isolation, and source reconciliation
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): multi-step approval queue, optimistic version conflict blocking, compensating transactions, and idempotency-key recovery
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): Korean PII redaction, email/document injection blocking, RBAC boundaries, and audit logging
- [`skills/kr-public-api`](../../skills/kr-public-api/SKILL.md) · [`capstone/`](../../capstone/README.md): National Tax Service business-status (`kr_nts_biz`) Replay/Live connector and ERP/PMS cross-check and audit-log workbench
