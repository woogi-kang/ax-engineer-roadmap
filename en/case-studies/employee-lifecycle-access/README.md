# Case: Employee lifecycle account and access operations

<!-- case-boundary:start -->
## Current scope and designed target

| Scope | Write impact | Autonomy | Related P stages |
|---|---|---|---|
| Current public artifact | No external write | A0 | None |
| Designed target | Approved sandbox write | A1-A3 | P1, P2, P3, P4, P5 |

Current values cover only what this repository can reproduce. A current P label identifies a stage with implemented functionality, not completion of all its exit criteria. The designed target is not yet an implemented scope or evidence of organizational outcomes.
<!-- case-boundary:end -->

The published assets are design documentation and metadata. The problem and current workflow below are exercise assumptions; no input set, executable code, execution logs, or acceptance results are published for this case yet. Target flows, evaluations, and deliverables describe work still to implement and verify.

The case-specific P-stage tables supplement the [common project exit criteria](../../projects/README.md). They do not waive P1's minimum evaluation count or independent review, and a P4 plan or readiness document does not establish a passed production pilot.

> Public-case use: The [public case-to-practice table](../../research/public-case-application-map.md) applies G02's move from HR guidance to transfers and employment verification. This case practices task drafts and approval first, permits only approved account and access changes in a sandbox, and hands conflicts or high-risk requests to IT and security.

When an employee's status changes, accounts, permissions, devices, and initial work should change with it. This case goes beyond generating onboarding instructions. It prepares the required changes, allows only approved actions in test systems, and keeps cancellation and offboarding recoverable.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FG12 Amazon (`STOPPED`): When past decisions are the training labels, add group-level outcome gaps as an evaluation metric and never use the ranking for automatic rejection.
<!-- failure-cases:end -->

## 1. Case type and current evidence

- Type: workflow
- Domain: people and collaboration
- Current stage: simulation design
- Practice path: P1–P5
- External impact: approved account and permission changes in sandboxes

A `ready` status means the document is ready for practice. It does not mean the workflow has provisioned or revoked live access or improved onboarding time or security outcomes.

## 2. Problem and users

| Item | Description |
|---|---|
| Trigger | Confirmed hire, role or department transfer, leave or return, confirmed departure |
| Primary users | People Ops, recruiters, managers, IT and security, new employees |
| Owners | People Ops owns employee status; managers and data owners own work access; IT and security execute account changes |
| Common problems | Missing requests, excessive access, accounts left after a canceled hire, delayed offboarding, unclear completion |
| Failure impact | Delayed work, sensitive-data exposure, wasted licenses, incomplete audit evidence |

## 3. Current and target flow

```text
Current
Send employee changes through email or chat
→ re-enter the same information in each system
→ process approvals and account creation separately
→ rely on memory to find missing work

Target
Receive a confirmed lifecycle event
→ verify identity, role, effective date, and version
→ draft required accounts, access, devices, and initial work
→ obtain manager, data-owner, and IT approval
→ apply approved changes idempotently in sandboxes
→ reconcile actual state and record completion
```

A canceled hire, role change, or revised departure date does not overwrite the earlier request. The workflow keeps the relationship between versions and prepares compensation or revocation for work that already ran.

### Core bottlenecks in the baseline flow

- Manual chat handoffs across HRIS, IdP, work SaaS, and ITSM regularly cause duplicate-identity collisions and executions based on stale approvals after a role change.
- Canceled hires and offboardings frequently leave orphaned SaaS licenses or active tokens behind, creating security exposure and audit gaps.

## 4. Authoritative information by system

| System | Authoritative information | Decision it does not own |
|---|---|---|
| HRIS or recruiting system | Employee identifier, employment status, organization, start and end dates | Need for work access |
| Identity provider | Actual account, group, session, and MFA state | Employment status |
| Work SaaS | Workspace, project access, and licenses | Employment status |
| ITSM and MDM | Device and support-request state | Access approval |
| Slack or email | Approval requests and notifications | Employee source record |
| Audit store | Request, approval, action, and revocation events | Replacement for source systems |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `request_id` · `employee_id` | UUID · `EMP-1042` | Blocks duplicate execution and unresolved identity collisions |
| Input | `lifecycle_event` · `effective_at` | `hire\|transfer\|leave\|cancel\|offboard` · ISO-8601 | Links to prior request instead of overwriting history |
| Input | `role_version` · `policy_version` | `v4` · `access-matrix-2026.2` | Invalidates pending approval if role or access matrix changes |
| Output | `target_system_grants[]` | System + role + sensitivity array | Prohibits automatic privileged administrator grants |
| Output | `manager_approver_id` · `security_approver_id` | String | Separates manager work-access approval from security/data-owner approval |
| Output | `idempotency_key` · `decision_status` | `emp:{employee_id}:{event}:v{role_version}` · Status | Records per-system partial success and pending retries explicitly |
| Output | `revocation_token_ref` | Session/token revocation ID | Tracks IdP session kill and manual revocation for cancels/offboarding |

## 5. Execution rules

Every request carries `employee_id`, `lifecycle_event`, `effective_at`, `role_version`, and `request_id`. Before action, the workflow checks whether the request already ran and whether employee state changed after the request was created.

- AI drafts work and flags missing or conflicting information.
- The manager approves work-role and project access.
- A data owner or security owner separately approves sensitive systems.
- IT applies only approved changes in sandboxes.
- Privileged administrator access and live production accounts are never granted automatically.

## 6. P1–P5 practice path

| Stage | Practice | Exit criterion |
|---|---|---|
| P1 | Draft work from synthetic employee events | Pass missing, duplicate, and role-conflict evaluations |
| P2 | Review before-and-after state by approver | Record approval, edits, rejection, and reasons |
| P3 | Provision and revoke in IdP and SaaS sandboxes | Test duplicates, partial failure, and canceled-hire recovery |
| P4 | Design a bounded low-privilege pilot | Prepare manual fallback, stop, and handoff criteria Planning gate only, not a complete P4 pass. |
| P5 | Reuse rules in a second access workflow | Separate reused contracts from new exceptions |

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic lifecycle events (≥3 each for hires, transfers, leaves/returns, offboardings, canceled hires, identity collisions, mid-approval role changes, and partial SaaS failures).
- **False-auto and security thresholds**: `0` unapproved privileged or sensitive grants, `0` residual high-risk sessions/access after offboarding or canceled-hire drills, `0` stale-approval executions after role changes, `0` auto-merged identity collisions, and `0` hidden partial failures.
- **Operating unit cost check**: Calculate `(workflow/sandbox execution cost + manager, security, and IT review labor + manual revocation/compensation cost) / (lifecycle requests reconciled cleanly against source systems, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when completed reconciled requests equal `0`.

## 7. Evaluation and recovery

| Injected failure | What to verify | Recovery |
|---|---|---|
| Duplicate employee identity | Block action before identity resolution | Send to review and merge manually |
| Hire canceled just before start | Find created accounts and device requests | Disable accounts, cancel requests, revoke tokens |
| Role changes during approval | Block stale approval | Reapprove the new role version |
| Only some SaaS actions succeed | Expose partial success | Decide which successes remain and retry the rest |
| Offboarding revocation fails | Block high-risk access first | Revoke sessions and tokens, then follow the manual runbook |

Measure approval delay, correction effort, partial failures, residual access after departure, and recovery time rather than account count alone.

## 8. Deliverables and limits

Planned deliverables are synthetic lifecycle events, a role-access matrix, approval records, sandbox action logs, failure-injection results, and revocation-drill records.

The case has not connected to a live organization's accounts or devices. Roles, approvers, account structures, licenses, labor processes, and security controls must be confirmed locally.

### Operational handoff and runbook criteria

- **Manual fallback**: On HRIS sync lag or IdP/SaaS API outage, immediately revert to IT and security's manual provisioning and revocation checklists.
- **Stop triggers**: Pause automated provisioning immediately and alert security and People Ops on any residual offboarded access, any stale-approval grant, or any unapproved privileged-access attempt.
- **Revocation and compensation**: On offboarding failure, kill IdP sessions and tokens first before following the manual revocation runbook; on canceled hires, trace every account and device request tied to the prior `request_id` for compensation.
- **Handoff readiness**: IT and security operations staff must run canceled-hire compensation, partial SaaS retry, and emergency offboarding session revocation from the runbook without the builder.

## 9. Reuse decision

Employee-event schemas, approval matrices, idempotency keys, partial-failure states, and revocation procedures are reuse candidates. Promote them only after a second access workflow uses them successfully.

### Related runnable code in this repository

No case-specific lifecycle pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/02-process-redesign`](../../../labs/02-process-redesign/README.md): explicit state machine blocking illegal transitions and enforcing approval boundaries
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): SQLite durable approval queue, optimistic version conflict blocking, compensating transactions, and idempotency-key recovery
- [`labs/09-enterprise-security`](../../../labs/09-enterprise-security/README.md): AI Gateway, RBAC access boundaries/cache isolation, and audit logging
- [`labs/10-llmops-operations`](../../../labs/10-llmops-operations/README.md): correlation-ID tracing, circuit breaker auto-halt, and incident memos
