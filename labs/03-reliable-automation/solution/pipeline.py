"""Reference production implementation for Lab 03: AX Desk v0.3 Settlement Pipeline."""

from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class OrderRecord:
    order_id: str
    business_date: str  # YYYY-MM-DD
    amount: int
    status: str  # "paid" | "cancelled"


@dataclass(frozen=True)
class SettlementBatch:
    report_date: str  # YYYY-MM-DD
    revision: int
    cutoff_closed: bool
    expected_row_count: int
    orders: list[OrderRecord]
    expected_ledger_total: int | None = None
    trigger_source: str = "schedule"  # "schedule" | "webhook"

    @property
    def idempotency_key(self) -> str:
        return f"{self.report_date}:rev{self.revision}"


@dataclass(frozen=True)
class SettlementReport:
    report_date: str
    revision: int
    idempotency_key: str
    paid_order_count: int
    cancelled_order_count: int
    exact_duplicates_removed: int
    total_amount: int
    order_ids: list[str]


@dataclass(frozen=True)
class PipelineResult:
    status: str  # "PUBLISHED" | "DEFERRED" | "SUPERSEDED" | "FAILED_DLQ"
    published: bool
    from_cache: bool
    reason: str | None
    report: SettlementReport | None


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class SettlementPipeline:
    """SQLite-backed idempotent settlement report pipeline with DLQ & reconciliation."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def _transaction(self, *, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
            try:
                yield conn
                conn.execute("COMMIT")
            except BaseException:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                raise

    def _init_db(self) -> None:
        with closing(self._connect()) as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS settlement_runs (
                    idempotency_key TEXT PRIMARY KEY,
                    report_date TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS published_reports (
                    report_date TEXT PRIMARY KEY,
                    revision INTEGER NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS dlq_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idempotency_key TEXT NOT NULL,
                    report_date TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def _record_dlq(
        self,
        batch: SettlementBatch,
        *,
        reason: str,
        details: dict[str, object],
        conn: sqlite3.Connection | None = None,
    ) -> PipelineResult:
        params = (
            batch.idempotency_key,
            batch.report_date,
            batch.revision,
            reason,
            json.dumps(details, ensure_ascii=False),
            _utc_now(),
        )
        sql = """
            INSERT INTO dlq_events (
                idempotency_key, report_date, revision, reason, details_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
        """
        if conn is not None:
            conn.execute(sql, params)
        else:
            with self._transaction(immediate=True) as own_conn:
                own_conn.execute(sql, params)
        return PipelineResult(
            status="FAILED_DLQ",
            published=False,
            from_cache=False,
            reason=reason,
            report=None,
        )

    def process_batch(self, batch: SettlementBatch) -> PipelineResult:
        """Run the full settlement pipeline for a batch."""
        # 1. Defer when daily cutoff is not yet closed (never emit a false 0-won report)
        if not batch.cutoff_closed:
            return PipelineResult(
                status="DEFERRED",
                published=False,
                from_cache=False,
                reason="cutoff_not_closed",
                report=None,
            )

        # Single BEGIN IMMEDIATE transaction eliminates TOCTOU race between
        # idempotency lookup and atomic insert of settlement_runs/published_reports.
        with self._transaction(immediate=True) as conn:
            # 2. Idempotency check (schedule + webhook duplicate triggers return cached report)
            row = conn.execute(
                """
                SELECT payload_json FROM settlement_runs
                WHERE idempotency_key = ? AND status = 'PUBLISHED'
                """,
                (batch.idempotency_key,),
            ).fetchone()
            if row is not None:
                cached = SettlementReport(**json.loads(row["payload_json"]))
                return PipelineResult(
                    status="PUBLISHED",
                    published=False,
                    from_cache=True,
                    reason="idempotent_cache_hit",
                    report=cached,
                )

            # A revision that arrives after a newer one is already published must not
            # report published=True, or the caller would send out the old numbers.
            newer = conn.execute(
                "SELECT revision FROM published_reports WHERE report_date = ? AND revision > ?",
                (batch.report_date, batch.revision),
            ).fetchone()
            if newer is not None:
                return PipelineResult(
                    status="SUPERSEDED",
                    published=False,
                    from_cache=False,
                    reason="newer_revision_published",
                    report=None,
                )

            # 3. Business-date filtering and expected row count validation
            date_orders = [o for o in batch.orders if o.business_date == batch.report_date]
            if len(date_orders) != batch.expected_row_count:
                return self._record_dlq(
                    batch,
                    reason="row_count_mismatch",
                    details={
                        "expected_row_count": batch.expected_row_count,
                        "actual_row_count": len(date_orders),
                    },
                    conn=conn,
                )

            # 4. Deduplicate exact duplicates and halt on conflicting duplicate order IDs
            grouped: dict[str, list[OrderRecord]] = defaultdict(list)
            for order in date_orders:
                grouped[order.order_id].append(order)

            deduped: list[OrderRecord] = []
            exact_duplicates_removed = 0
            conflicts: list[dict[str, object]] = []

            for order_id, records in grouped.items():
                signatures = {(r.amount, r.status) for r in records}
                if len(signatures) > 1:
                    conflicts.append(
                        {
                            "order_id": order_id,
                            "variants": [asdict(r) for r in records],
                        }
                    )
                else:
                    deduped.append(records[0])
                    exact_duplicates_removed += len(records) - 1

            if conflicts:
                return self._record_dlq(
                    batch,
                    reason="conflicting_duplicate_order",
                    details={"conflicts": conflicts},
                    conn=conn,
                )

            # 5. Exclude cancelled orders and aggregate
            paid_orders = [o for o in deduped if o.status == "paid"]
            cancelled_count = sum(1 for o in deduped if o.status == "cancelled")
            total_amount = sum(o.amount for o in paid_orders)

            # 6. Source reconciliation check against expected ledger total
            if (
                batch.expected_ledger_total is not None
                and total_amount != batch.expected_ledger_total
            ):
                return self._record_dlq(
                    batch,
                    reason="reconciliation_mismatch",
                    details={
                        "expected_ledger_total": batch.expected_ledger_total,
                        "computed_total": total_amount,
                    },
                    conn=conn,
                )

            # 7. Atomic publish inside the same BEGIN IMMEDIATE SQLite transaction
            report = SettlementReport(
                report_date=batch.report_date,
                revision=batch.revision,
                idempotency_key=batch.idempotency_key,
                paid_order_count=len(paid_orders),
                cancelled_order_count=cancelled_count,
                exact_duplicates_removed=exact_duplicates_removed,
                total_amount=total_amount,
                order_ids=sorted(o.order_id for o in paid_orders),
            )
            payload_json = json.dumps(asdict(report), ensure_ascii=False)
            now = _utc_now()

            conn.execute(
                """
                INSERT INTO settlement_runs (
                    idempotency_key, report_date, revision, status, payload_json, created_at
                ) VALUES (?, ?, ?, 'PUBLISHED', ?, ?)
                """,
                (batch.idempotency_key, batch.report_date, batch.revision, payload_json, now),
            )
            conn.execute(
                """
                INSERT INTO published_reports (
                    report_date, revision, idempotency_key, payload_json, updated_at
                ) VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(report_date) DO UPDATE SET
                    revision = excluded.revision,
                    idempotency_key = excluded.idempotency_key,
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at
                WHERE excluded.revision >= published_reports.revision
                """,
                (batch.report_date, batch.revision, batch.idempotency_key, payload_json, now),
            )

        return PipelineResult(
            status="PUBLISHED",
            published=True,
            from_cache=False,
            reason=None,
            report=report,
        )

    def get_published_report(self, report_date: str) -> SettlementReport | None:
        """Fetch the latest verified published report for report_date."""
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT payload_json FROM published_reports WHERE report_date = ?",
                (report_date,),
            ).fetchone()
        if row is None:
            return None
        return SettlementReport(**json.loads(row["payload_json"]))

    def list_dlq_events(self, report_date: str | None = None) -> list[dict[str, object]]:
        """List DLQ events, optionally filtered by report_date."""
        with closing(self._connect()) as conn:
            if report_date is None:
                rows = conn.execute(
                    "SELECT * FROM dlq_events ORDER BY id ASC"
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM dlq_events WHERE report_date = ? ORDER BY id ASC",
                    (report_date,),
                ).fetchall()
        return [
            {
                "id": r["id"],
                "idempotency_key": r["idempotency_key"],
                "report_date": r["report_date"],
                "revision": r["revision"],
                "reason": r["reason"],
                "details": json.loads(r["details_json"]),
                "created_at": r["created_at"],
            }
            for r in rows
        ]
