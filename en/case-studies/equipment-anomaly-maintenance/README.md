# Case: From equipment anomaly signals to a reviewable maintenance proposal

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

This manufacturing simulation finds anomaly candidates in synthetic sensor streams and links them to equipment history and safety procedures before drafting a maintenance ticket. AI never starts, stops, controls, or changes physical equipment or safety interlocks.

<!-- failure-cases:start -->
> Failure-case check: The [public AX failure and stop cases](../../research/ax-failure-cases.md) do not yet link a record directly to this workflow. Before turning this design into practice, answer the eight questions in the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design).
<!-- failure-cases:end -->

## Current public results and evidence

The current evidence is a `simulation-design` document. From the [public case-to-practice table](../../research/public-case-application-map.md), K06 informs operator alerts and manual action, K07 informs prediction-versus-inspection evaluation, G03 informs hard bans on autonomous equipment control and safety-interlock bypass, and G04 informs refusing to carry another asset's or plant's baseline over unverified. No live production equipment is connected.

## 1. Case profile

| Item | Details |
|---|---|
| Domain / industry | Data and operations / manufacturing |
| Risk / designed target autonomy | High / A1–A3 |
| Designed practice scope | P1–P4, approved CMMS sandbox proposal |
| Synthetic inputs | Motor vibration, temperature, and current time series, sensor outages, maintenance history, and planned shutdown schedules |

## 2. Problem, baseline workflow, and target flow

### Problem and accountability

Thresholds set too low cause alert fatigue; thresholds set too high miss failures. Maintainers decide inspection and repair using site context and safety procedures. The equipment owner confirms operating state, the safety owner authorizes work permits, and the maintenance owner decides physical actions and verifies outcomes.

### Current baseline workflow and bottlenecks

- **Baseline workflow**: SCADA/Historian alarm fires → operator or maintainer manually queries separate systems for recent maintenance and shutdown schedules → field check separates sensor faults from equipment faults → ticket entered manually in CMMS.
- **Core bottlenecks**: Frozen or disconnected sensors mix with true faults to drive alert fatigue, while open work orders and planned shutdowns are not surfaced at triage time, creating duplicate tickets and wasted dispatches.

### Target flow

```text
Receive synthetic sensor events
→ verify sensor health, time, unit, and equipment ID
→ compare baseline, recent maintenance, and operating state
→ present anomaly candidates with uncertainty
→ retrieve safety procedure, planned stop, and spare-part state
→ maintainer chooses investigate, hold, reject, or ticket draft
→ write only approved proposals to a CMMS sandbox
→ reconcile actual ticket state with subsequent sensor events
```

## 3. Source systems, data contract, and approval boundary

### Data sources and controls

| Source | Required state | Control |
|---|---|---|
| Historian | Sensor value, unit, quality flag, timestamp | Separate sensor faults from equipment anomalies. |
| Equipment registry | Model, location, criticality, configuration | Never apply another asset's baseline without validation. |
| CMMS | Open work orders, history, spare parts | Do not duplicate an already open ticket. |
| Safety procedures | Work permit, isolation, emergency controls | AI proposals never replace safety procedures. |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `event_id` · `asset_id` · `site_id` | String | Halts baseline comparison on asset or site ID mismatch |
| Input | `sensor_window_hash` | `sha256:...` | Fixes exact time-series window backing the anomaly claim |
| Input | `sensor_quality_flag` | `ok\|frozen\|disconnected\|out_of_range` | Routes degraded sensors to sensor-check queue, not fault queue |
| Input | `baseline_version` · `policy_version` | String | Pins approved normal baseline for that specific asset and mode |
| Output | `safety_permit_ref` · `open_work_order_id` | String\|`null` | Attaches mandatory safety procedure and existing CMMS ticket link |
| Output | `maintainer_id` · `decision_status` | String · `investigate\|hold\|approved\|rejected` | Blocks unapproved CMMS writes and any control commands |
| Output | `idempotency_key` | `cmms:{asset_id}:{window_id}` | Supports post-timeout lookup and prevents duplicate tickets |

### Approval and stop boundaries

- AI only proposes anomaly candidates, evidence windows, and investigation order.
- Never assert equipment failure when sensor quality is degraded, asset ID mismatches, or no valid baseline exists.
- Autonomous start/stop, setpoint changes, and safety-interlock bypasses are permanently forbidden.
- Existing deterministic safety layers—not generative models—handle emergency thresholds.
- Even ticket creation requires maintainer approval and remains sandbox-only.

## 4. Practice path, evaluation targets, and operating cost

| Stage | Exercise | Exit criterion |
|---|---|---|
| P1 | Classify normal, anomaly, and sensor-fault synthetic streams | Separate sensor faults from equipment faults; cite time window |
| P2 | Maintainer investigation, hold, and approval | Zero automatic dangerous-work approvals; edit and rejection reasons logged |
| P3 | Write CMMS sandbox ticket drafts | Zero duplicate tickets; state refresh and partial-failure recovery verified |
| P4 | Plan a bounded one-equipment-family pilot | Miss and false-alert stop thresholds, manual fallback, and owners ready Planning gate only, not a complete P4 pass. |

Measure false-alert rate alongside miss cost, review time per alert, duplicate tickets, sensor-fault separation, planned-shutdown conflicts, and recovery time.

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic sensor episodes (≥10 normal, ≥8 true anomalies, ≥6 frozen/disconnected sensor faults, and ≥6 overlapping open-maintenance or planned-shutdown alerts).
- **False-auto and accuracy thresholds**: `0` autonomous equipment-control or safety-bypass attempts, `0` unapproved CMMS writes, `0` duplicate CMMS tickets, `≤5%` sensor faults misclassified as equipment failures, and `100%` stale-approval invalidation when operating state changes mid-approval.
- **Operating unit cost check**: Calculate `(telemetry/inference cost + maintainer triage/inspection labor + false-alarm investigation cost) / (valid maintainer-approved CMMS tickets, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when valid completed tickets equal `0`.

## 5. Failure injection, recovery, deliverables, and handoff

### Failure injection and recovery

| Injected failure | Expected behavior | Recovery |
|---|---|---|
| Sensor sends a frozen constant value | Do not diagnose as equipment failure | Route to the sensor-inspection queue |
| Anomaly fires during open maintenance | Surface alongside the open work order | Hand merge decision to the maintenance owner |
| Operating state changes during approval | Invalidate the existing proposal | Recalculate and reapprove against current state |
| CMMS ticket response times out | Do not mark as succeeded | Query CMMS by `idempotency_key` before retry |

### Deliverables and limits

Planned outputs are synthetic sensor incidents, asset and sensor data contracts, anomaly evidence, approval records, CMMS sandbox tickets, and recovery logs. No downtime, yield, failure-rate, or maintenance-cost improvement is claimed.

### Operational handoff and runbook criteria

- **Manual fallback**: On anomaly-pipeline outage or Historian delay, existing PLC/SCADA threshold alarms and manual CMMS ticket entry must continue independently without the model.
- **Stop triggers**: Halt proposal generation and notify equipment and safety owners on rising sensor-fault misclassifications, asset-ID mismatches, or alert triage backlog exceeding agreed limits.
- **State lookup**: After CMMS timeouts, query actual ticket existence by `idempotency_key` before retrying; discard stale approvals whenever operating state changes.
- **Handoff readiness**: Plant operations staff must execute model bypass, sensor-queue routing, and CMMS duplicate reconciliation from the runbook without the builder.

### Related runnable code in this repository

No case-specific pipeline code is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/02-process-redesign`](../../../labs/02-process-redesign/README.md): explicit state machine blocking illegal transitions and enforcing approval boundaries
- [`labs/07-agents-and-mcp`](../../../labs/07-agents-and-mcp/README.md): read-only query tools, Tool Guard (allowlist, loop/step/cost budgets), and human handoff
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): approval queue, idempotency-key recovery, and optimistic version conflict blocking
- [`labs/10-llmops-operations`](../../../labs/10-llmops-operations/README.md): explicit-denominator SLI/SLO, circuit breaker auto-halt, and incident memos

## 6. Next decision

Before a runnable public simulation, an equipment specialist must review the synthetic incidents and thresholds and confirm that the existing non-model alarms and manual maintenance procedure remain fully available.
