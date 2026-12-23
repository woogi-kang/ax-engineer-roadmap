"""Automated verification tests for Lab 03 (AX Desk v0.3 Reliable Automation)."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

LAB_DIR = Path(__file__).resolve().parents[1]


def _load_target_module() -> ModuleType:
    target = os.getenv("AX_LAB_TARGET", "solution").strip().lower()
    if target not in {"starter", "solution"}:
        raise ValueError(f"AX_LAB_TARGET must be 'starter' or 'solution', got {target!r}")
    module_path = LAB_DIR / target / "pipeline.py"
    mod_name = f"lab03_{target}"
    spec = importlib.util.spec_from_file_location(mod_name, module_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


pipe_mod = _load_target_module()
OrderRecord = pipe_mod.OrderRecord
SettlementBatch = pipe_mod.SettlementBatch
SettlementPipeline = pipe_mod.SettlementPipeline


def _sample_orders() -> list[OrderRecord]:
    return [
        OrderRecord("O-1001", "2026-12-01", 25_000, "paid"),
        OrderRecord("O-1002", "2026-12-01", 15_000, "paid"),
        OrderRecord("O-1002", "2026-12-01", 15_000, "paid"),  # exact duplicate
        OrderRecord("O-1003", "2026-12-01", 12_000, "cancelled"),  # cancelled
        OrderRecord("O-1004", "2026-12-01", 30_000, "paid"),
        OrderRecord("O-1005", "2026-12-01", 10_000, "paid"),
        OrderRecord("O-2001", "2026-12-02", 99_000, "paid"),  # different date
    ]


def test_defers_when_cutoff_not_closed_instead_of_reporting_zero(tmp_path: Path) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    res = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=False,
            expected_row_count=0,
            orders=[],
        )
    )
    assert res.status == "DEFERRED"
    assert res.published is False
    assert res.reason == "cutoff_not_closed"
    assert res.report is None
    assert pipe.get_published_report("2026-12-01") is None


def test_publishes_clean_batch_excluding_cancelled_other_dates_and_exact_duplicates(
    tmp_path: Path,
) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    batch = SettlementBatch(
        report_date="2026-12-01",
        revision=1,
        cutoff_closed=True,
        expected_row_count=6,
        orders=_sample_orders(),
        expected_ledger_total=80_000,
    )
    res = pipe.process_batch(batch)
    assert res.status == "PUBLISHED"
    assert res.published is True
    assert res.from_cache is False
    assert res.report is not None
    assert res.report.paid_order_count == 4
    assert res.report.cancelled_order_count == 1
    assert res.report.exact_duplicates_removed == 1
    assert res.report.total_amount == 80_000
    assert res.report.order_ids == ["O-1001", "O-1002", "O-1004", "O-1005"]


def test_duplicate_trigger_returns_cached_report_without_double_publish(tmp_path: Path) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    webhook_batch = SettlementBatch(
        report_date="2026-12-01",
        revision=1,
        cutoff_closed=True,
        expected_row_count=6,
        orders=_sample_orders(),
        expected_ledger_total=80_000,
        trigger_source="webhook",
    )
    schedule_batch = SettlementBatch(
        report_date="2026-12-01",
        revision=1,
        cutoff_closed=True,
        expected_row_count=6,
        orders=_sample_orders(),
        expected_ledger_total=80_000,
        trigger_source="schedule",
    )

    first = pipe.process_batch(webhook_batch)
    second = pipe.process_batch(schedule_batch)

    assert first.published is True
    assert second.status == "PUBLISHED"
    assert second.published is False
    assert second.from_cache is True
    assert second.reason == "idempotent_cache_hit"
    assert second.report == first.report


def test_deferred_cutoff_does_not_block_subsequent_closed_batch(tmp_path: Path) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    early = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=False,
            expected_row_count=0,
            orders=[],
        )
    )
    assert early.status == "DEFERRED"

    closed = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=6,
            orders=_sample_orders(),
            expected_ledger_total=80_000,
        )
    )
    assert closed.status == "PUBLISHED"
    assert closed.published is True
    assert closed.report is not None and closed.report.total_amount == 80_000


def test_conflicting_duplicate_order_halts_routes_to_dlq_and_preserves_prior_report(
    tmp_path: Path,
) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    ok = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=6,
            orders=_sample_orders(),
            expected_ledger_total=80_000,
        )
    )
    assert ok.status == "PUBLISHED"

    bad_rev2 = SettlementBatch(
        report_date="2026-12-01",
        revision=2,
        cutoff_closed=True,
        expected_row_count=2,
        orders=[
            OrderRecord("O-1001", "2026-12-01", 25_000, "paid"),
            OrderRecord("O-1001", "2026-12-01", 28_000, "paid"),
        ],
    )
    res = pipe.process_batch(bad_rev2)

    assert res.status == "FAILED_DLQ"
    assert res.published is False
    assert res.reason == "conflicting_duplicate_order"
    assert res.report is None

    dlq = pipe.list_dlq_events("2026-12-01")
    assert len(dlq) == 1
    assert dlq[0]["reason"] == "conflicting_duplicate_order"

    # Prior verified rev1 report MUST remain intact
    preserved = pipe.get_published_report("2026-12-01")
    assert preserved is not None
    assert preserved.revision == 1
    assert preserved.total_amount == 80_000


def test_reconciliation_mismatch_routes_to_dlq_and_preserves_prior_report(
    tmp_path: Path,
) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=6,
            orders=_sample_orders(),
            expected_ledger_total=80_000,
        )
    )

    mismatch_rev2 = SettlementBatch(
        report_date="2026-12-01",
        revision=2,
        cutoff_closed=True,
        expected_row_count=6,
        orders=_sample_orders(),
        expected_ledger_total=95_000,  # disagrees with 80,000
    )
    res = pipe.process_batch(mismatch_rev2)
    assert res.status == "FAILED_DLQ"
    assert res.reason == "reconciliation_mismatch"
    assert pipe.get_published_report("2026-12-01").revision == 1
    assert len(pipe.list_dlq_events("2026-12-01")) == 1


def test_row_count_mismatch_routes_to_dlq(tmp_path: Path) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    res = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=10,  # actual is 6
            orders=_sample_orders(),
        )
    )
    assert res.status == "FAILED_DLQ"
    assert res.reason == "row_count_mismatch"
    assert pipe.get_published_report("2026-12-01") is None


def test_newer_valid_revision_updates_published_report(tmp_path: Path) -> None:
    pipe = SettlementPipeline(tmp_path / "settlement.db")
    pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=6,
            orders=_sample_orders(),
            expected_ledger_total=80_000,
        )
    )

    rev2_orders = _sample_orders() + [
        OrderRecord("O-1006", "2026-12-01", 20_000, "paid"),
    ]
    res2 = pipe.process_batch(
        SettlementBatch(
            report_date="2026-12-01",
            revision=2,
            cutoff_closed=True,
            expected_row_count=7,
            orders=rev2_orders,
            expected_ledger_total=100_000,
        )
    )
    assert res2.status == "PUBLISHED"
    assert res2.published is True
    latest = pipe.get_published_report("2026-12-01")
    assert latest is not None
    assert latest.revision == 2
    assert latest.total_amount == 100_000

    # An older revision that arrives late must not claim to be published
    late_db = SettlementPipeline(tmp_path / "late.db")

    def _batch(revision: int, amount: int) -> SettlementBatch:
        return SettlementBatch(
            report_date="2026-12-01",
            revision=revision,
            cutoff_closed=True,
            expected_row_count=1,
            orders=[OrderRecord("O-1001", "2026-12-01", amount, "paid")],
            expected_ledger_total=amount,
        )

    assert late_db.process_batch(_batch(2, 28_000)).published is True
    late = late_db.process_batch(_batch(1, 25_000))
    assert late.status == "SUPERSEDED"
    assert late.published is False
    assert late.reason == "newer_revision_published"
    assert late.report is None
    assert late_db.get_published_report("2026-12-01").total_amount == 28_000
    assert late_db.list_dlq_events("2026-12-01") == []


def test_concurrent_duplicate_triggers_serialize_without_toctou_race(tmp_path: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor

    pipe = SettlementPipeline(tmp_path / "settlement.db")
    batch = SettlementBatch(
        report_date="2026-12-01",
        revision=1,
        cutoff_closed=True,
        expected_row_count=6,
        orders=_sample_orders(),
        expected_ledger_total=80_000,
    )

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: pipe.process_batch(batch), range(4)))

    assert all(r.status == "PUBLISHED" for r in results)
    assert sum(1 for r in results if r.published) == 1
    assert sum(1 for r in results if r.from_cache) == 3
    assert all(r.report is not None and r.report.total_amount == 80_000 for r in results)
