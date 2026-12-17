# Case: From inventory exceptions to purchase and transfer proposals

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

> Public-case use: The [public case-to-practice table](../../research/public-case-application-map.md) applies G06's state refresh and cause candidates. The workflow refreshes inventory and purchase-order state before proposing work and records only owner-approved purchase or transfer proposals in the sandbox.

Reordering whenever inventory crosses a threshold can create excess stock or duplicate orders. This case combines current stock, committed orders, inbound supply, stock in other locations, and supplier constraints to present accountable operators with bounded options.

<!-- failure-cases:start -->
> Failure-case check: These records from the [public AX failure and stop cases](../../research/ax-failure-cases.md) are linked to this workflow. Check the items below before turning this design into practice, and use the [capstone design checklist](../../research/ax-failure-cases.md#checklist-for-capstone-design) for the rest.
>
> - FG10 Zillow Group (Zillow Offers) (`STOPPED`): When model error turns directly into money, put volume limits, error tolerance and automatic scale-down triggers into the execution contract.
<!-- failure-cases:end -->

## 1. Case type and current evidence

- Type: workflow
- Domain: data and operations
- Current stage: simulation design
- Practice path: P1–P4
- External impact: approved proposals written only to procurement and warehouse sandboxes

The case uses synthetic inventory, order, and supplier data. It does not place a real purchase order or warehouse transfer.

## 2. Problem and users

| Item | Description |
|---|---|
| Trigger | Stock below threshold, demand spike, inbound delay, location-level stockout risk |
| Primary users | Inventory operators, procurement, warehouse operations, sales and demand planning |
| Owners | Operations owns stock state; procurement owns supplier terms; sales and operations owners set customer and channel priorities |
| Common problems | Stale snapshots, missing in-transit stock, duplicate orders, changed lead times, missing substitution rules |
| Failure impact | Stockouts, excess inventory, expedite cost, location imbalance, canceled supplier orders |

## 3. Target flow

### Current baseline workflow and bottlenecks

- **Baseline workflow**: Spot low-stock items on daily reports → manually check separate ERP purchase orders, WMS location/in-transit stock, and order spikes → calculate purchase or transfer quantities in spreadsheets and message procurement or warehouse leads.
- **Core bottlenecks**: Stale batch snapshots and uncounted open POs or in-transit stock frequently cause duplicate orders, while mid-approval demand spikes or lead-time shifts leave approved plans out of sync, producing both stockouts and excess inventory.

```text
Receive an inventory exception
→ reread stock, reservations, transfers, orders, and inbound supply
→ verify data time and item identifiers
→ compare purchase, transfer, and hold options
→ show evidence and expected impact to an operator
→ obtain amount, quantity, and item-level approval
→ record the proposal in a sandbox
→ verify actual state and follow-up events
```

## 4. Authoritative information by system

| System | Authoritative information | Boundary |
|---|---|---|
| ERP | Item, purchase order, accounting stock | May differ from real-time warehouse state |
| WMS | Available, reserved, and in-transfer stock by location | Requires aligned item identifiers |
| Order system | Confirmed order and cancellation state | Keep forecast separate from actual orders |
| Supplier and procurement system | Lead time, minimum quantity, existing orders | Verify that conditions are current |
| Operations ledger | Proposal, approval, action, and reconciliation events | Does not replace source-system quantity |

### Field-level input/output data contract

| Direction | Field | Type / example | Validation and control rule |
|---|---|---|---|
| Input | `exception_id` · `sku_id` · `warehouse_id` | String | Verifies ERP item-master and WMS location ID alignment |
| Input | `snapshot_as_of` · `source_snapshot_hash` | ISO-8601 · `sha256:...` | Blocks stale snapshots beyond max age; baseline for pre-write refresh |
| Input | `open_po_refs[]` · `in_transit_qty` | PO ID array · Integer | Nets open POs and in-transit stock to prevent duplicate orders |
| Input | `policy_version` | `replenish-rule-2026.2` | Pins safety stock, MOQ, and approval-tier thresholds |
| Output | `proposal_type` · `proposed_qty` | `purchase\|transfer\|hold` · Integer | Presents bounded options with snapshot evidence and impact |
| Output | `approver_id` · `decision_status` | String · `draft\|approved\|recalc_required\|rejected` | Enforces extra approver above thresholds and reapproval on drift |
| Output | `idempotency_key` | `inv:{sku_id}:{warehouse_id}:{snapshot_id}` | Blocks duplicate sandbox writes and tracks partial execution |

## 5. Control boundary

- AI explains the exception and compares purchase, transfer, and hold options.
- If data age exceeds the allowed threshold, refresh it instead of producing a proposal.
- Account for open purchase orders and stock in transit to prevent duplicates.
- High amount, quantity, or safety impact requires an additional approver.
- Automatic purchasing, supplier replacement, item substitution, and customer-order cancellation are excluded.
- If source state changes after approval, recalculate and reapprove before action.

## 6. P1–P4 practice path

| Stage | Practice | Exit criterion |
|---|---|---|
| P1 | Find exceptions and candidates in synthetic snapshots | Pass stale-data, negative-stock, and duplicate-order tests |
| P2 | Compare evidence and options in approval | Record edits, hold, and rejection reasons |
| P3 | Record proposals in procurement and WMS sandboxes | Test idempotency, state refresh, and partial-failure recovery |
| P4 | Plan a bounded item-family pilot | Prepare stop thresholds, manual purchasing, and reconciliation Planning gate only, not a complete P4 pass. |

### Quantitative evaluation targets and operating cost check

The figures below are **design acceptance gates** for implementation, not verified operating results.

- **Minimum synthetic evaluation set**: At least 30 synthetic inventory-exception scenarios (≥6 stale snapshots, ≥6 open-PO/in-transit duplicate traps, ≥6 mid-approval demand spikes, and ≥4 each for negative stock, partial execution, and supplier lead-time shifts).
- **False-auto and accuracy thresholds**: `0` proposals emitted from stale snapshots, `0` duplicate purchase proposals recorded, `0` executions surviving mid-approval state drift, `0` autonomous purchases or item substitutions, and `0` unlogged partial failures.
- **Operating unit cost check**: Calculate `(state-refresh/analysis cost + inventory/procurement review labor + partial-failure and expedite rework cost) / (approved proposals recorded and reconciled cleanly in sandboxes, excluding duplicates)` per [production operations](../../technical-foundations/production-operations.md). Report `N/A` when valid completed proposals equal `0`.

## 7. Failure injection and recovery

| Injected failure | What to verify | Recovery |
|---|---|---|
| Inventory snapshot is stale | Stop the proposal | Reread source state |
| Purchase order already exists | Prevent a duplicate | Link the existing order |
| Demand spikes during approval | Discard stale calculation | Recalculate and reapprove |
| Only the transfer record succeeds | Expose partial action | Hold the purchase proposal for operator review |
| Supplier lead time changes | Re-evaluate the proposal | Procurement decides on alternatives |

Measure stale-data blocks, duplicate proposals, operator edits, partial failures, recovery time, and post-action mismatch rather than recommendation acceptance alone.

## 8. Deliverables and limits

Planned deliverables are synthetic inventory events, data contracts, option comparisons, approval records, sandbox writes, and failure and recovery records.

There is no evidence of improved stockout rate, inventory turns, service level, or purchasing cost. Safety stock, lead time, substitution, and allocation rules require local definition.

### Operational handoff and runbook criteria

- **Manual fallback**: On WMS/ERP query failure or snapshot lag, immediately revert to daily stock reports and manual buyer purchase orders.
- **Stop triggers**: Pause automated proposal generation and notify operations and procurement owners on any stale-snapshot pass-through, duplicate order write, or post-action mismatch rate exceeding agreed thresholds.
- **Partial-execution and drift recovery**: When a warehouse transfer succeeds while the purchase write fails, hold the purchase proposal for operator review; discard and recalculate whenever demand or lead time shifts during approval.
- **Handoff readiness**: Operations and procurement staff must verify snapshot freshness, link existing open POs, and clear partial-execution queues from the runbook without the builder.

## 9. Reuse decision

State refresh, snapshot time, idempotent proposals, amount and quantity approvals, and a partial-failure ledger can be reused in other operations workflows only after second-workflow validation.

### Related runnable code in this repository

No case-specific replenishment pipeline is published yet (`simulation-design`), but learners can practice the underlying controls with these shared runnable labs:

- [`labs/03-reliable-automation`](../../../labs/03-reliable-automation/README.md): SQLite idempotent pipeline, delay holds, conflicting duplicate DLQ isolation, and source reconciliation
- [`labs/07-agents-and-mcp`](../../../labs/07-agents-and-mcp/README.md): read-only state-lookup tools, Tool Guard budgets/allowlists, and human handoff
- [`labs/08-hitl-workflows`](../../../labs/08-hitl-workflows/README.md): tiered approval queue, optimistic version conflict blocking on state drift, and compensating transactions
- [`labs/10-llmops-operations`](../../../labs/10-llmops-operations/README.md): explicit-denominator SLI/SLO, circuit breaker auto-halt/scale-down, and incident memos
