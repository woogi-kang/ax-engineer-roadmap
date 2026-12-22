"""Starter skeleton for Lab 03: AX Desk v0.3 Idempotent Settlement Pipeline (SQLite).

Fill in the TODOs below and run:
    AX_LAB_TARGET=starter pytest 03-reliable-automation/tests
"""

from __future__ import annotations

import json
import sqlite3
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


class SettlementPipeline:
    """SQLite-backed idempotent settlement report pipeline with DLQ & reconciliation."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        """Create settlement_runs, published_reports, and dlq_events tables.

        TODO:
        Create the 3 tables if they do not exist:
        - settlement_runs (idempotency_key PRIMARY KEY, report_date, revision, status, payload_json, created_at)
        - published_reports (report_date PRIMARY KEY, revision, idempotency_key, payload_json, updated_at)
        - dlq_events (id AUTOINCREMENT, idempotency_key, report_date, revision, reason, details_json, created_at)
        """
        raise NotImplementedError("Lab 03 starter TODO: implement SettlementPipeline._init_db()")

    def process_batch(self, batch: SettlementBatch) -> PipelineResult:
        """Run the full settlement pipeline for a batch.

        TODO:
        1. If not batch.cutoff_closed -> return DEFERRED (reason="cutoff_not_closed"), do NOT write to published_reports.
        2. Wrap the idempotency lookup, validation, and insert inside a single SQLite
           `BEGIN IMMEDIATE` transaction (and close connections with `contextlib.closing`)
           to prevent TOCTOU races between concurrent triggers.
           Check settlement_runs by batch.idempotency_key where status="PUBLISHED".
           If found -> return cached SettlementReport with published=False, from_cache=True, reason="idempotent_cache_hit".
           Otherwise, if published_reports already holds a newer revision for this report_date
           -> return SUPERSEDED (published=False, reason="newer_revision_published", report=None).
        3. Filter orders to o.business_date == batch.report_date.
           If len(date_orders) != batch.expected_row_count -> write DLQ ("row_count_mismatch") and return FAILED_DLQ.
        4. Group date_orders by order_id:
           - If an order_id has multiple rows with identical (amount, status): count exact duplicates removed, keep one.
           - If an order_id has conflicting (amount, status): write DLQ ("conflicting_duplicate_order") and return FAILED_DLQ
             without overwriting any previously published report.
        5. Exclude status == "cancelled" orders, compute paid_order_count and total_amount.
        6. If batch.expected_ledger_total is not None and total_amount != batch.expected_ledger_total:
           write DLQ ("reconciliation_mismatch") and return FAILED_DLQ without overwriting published_reports.
        7. Atomically record into settlement_runs and upsert published_reports, returning PUBLISHED (published=True, from_cache=False).
        """
        raise NotImplementedError("Lab 03 starter TODO: implement SettlementPipeline.process_batch()")

    def get_published_report(self, report_date: str) -> SettlementReport | None:
        """Fetch the latest verified published report for report_date."""
        raise NotImplementedError("Lab 03 starter TODO: implement get_published_report()")

    def list_dlq_events(self, report_date: str | None = None) -> list[dict[str, object]]:
        """List DLQ events, optionally filtered by report_date."""
        raise NotImplementedError("Lab 03 starter TODO: implement list_dlq_events()")
