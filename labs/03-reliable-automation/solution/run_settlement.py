"""CLI runner for Lab 03 (AX Desk v0.3): Idempotent Settlement Pipeline Demo."""

from __future__ import annotations

import tempfile
from pathlib import Path

from pipeline import OrderRecord, SettlementBatch, SettlementPipeline


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "settlement.db"
        pipe = SettlementPipeline(db_path)

        print("=== 1) 09:00 Schedule: Cutoff Not Closed Yet ===")
        res0 = pipe.process_batch(
            SettlementBatch(
                report_date="2026-12-01",
                revision=1,
                cutoff_closed=False,
                expected_row_count=0,
                orders=[],
                trigger_source="schedule",
            )
        )
        print(f"status={res0.status} published={res0.published} reason={res0.reason}")

        orders_rev1 = [
            OrderRecord("O-1001", "2026-12-01", 25_000, "paid"),
            OrderRecord("O-1002", "2026-12-01", 15_000, "paid"),
            OrderRecord("O-1002", "2026-12-01", 15_000, "paid"),  # exact duplicate
            OrderRecord("O-1003", "2026-12-01", 12_000, "cancelled"),  # excluded
            OrderRecord("O-1004", "2026-12-01", 30_000, "paid"),
            OrderRecord("O-1005", "2026-12-01", 10_000, "paid"),
            OrderRecord("O-2001", "2026-12-02", 99_000, "paid"),  # next day, ignored
        ]
        batch_rev1 = SettlementBatch(
            report_date="2026-12-01",
            revision=1,
            cutoff_closed=True,
            expected_row_count=6,
            orders=orders_rev1,
            expected_ledger_total=80_000,
            trigger_source="webhook",
        )

        print("\n=== 2) 09:07 Webhook: Revision 1 Published ===")
        res1 = pipe.process_batch(batch_rev1)
        print(
            f"status={res1.status} published={res1.published} from_cache={res1.from_cache} "
            f"paid={res1.report.paid_order_count} total={res1.report.total_amount:,} KRW"
        )

        print("\n=== 3) 09:10 Schedule: Duplicate Trigger (Idempotent Cache Hit) ===")
        res2 = pipe.process_batch(batch_rev1)
        print(
            f"status={res2.status} published={res2.published} from_cache={res2.from_cache} "
            f"reason={res2.reason}"
        )

        print("\n=== 4) 09:15 Revision 2 with Conflicting Duplicate -> DLQ (Rev 1 Preserved) ===")
        bad_rev2 = SettlementBatch(
            report_date="2026-12-01",
            revision=2,
            cutoff_closed=True,
            expected_row_count=2,
            orders=[
                OrderRecord("O-1001", "2026-12-01", 25_000, "paid"),
                OrderRecord("O-1001", "2026-12-01", 28_000, "paid"),  # conflict!
            ],
            trigger_source="webhook",
        )
        res3 = pipe.process_batch(bad_rev2)
        preserved = pipe.get_published_report("2026-12-01")
        print(f"status={res3.status} reason={res3.reason} dlq_count={len(pipe.list_dlq_events())}")
        print(
            f"Preserved published report: rev={preserved.revision} total={preserved.total_amount:,} KRW"
        )

        print("\n=== 5) 2026-12-02: Revision 2 First, Then a Late Revision 1 -> Superseded ===")

        def next_day(revision: int, amount: int) -> SettlementBatch:
            return SettlementBatch(
                report_date="2026-12-02",
                revision=revision,
                cutoff_closed=True,
                expected_row_count=1,
                orders=[OrderRecord("O-2001", "2026-12-02", amount, "paid")],
                expected_ledger_total=amount,
                trigger_source="webhook",
            )

        for batch in (next_day(2, 90_000), next_day(1, 99_000)):
            res = pipe.process_batch(batch)
            print(f"rev={batch.revision} status={res.status} published={res.published} reason={res.reason}")
        latest = pipe.get_published_report("2026-12-02")
        print(f"Kept published report: rev={latest.revision} total={latest.total_amount:,} KRW")


if __name__ == "__main__":
    main()
