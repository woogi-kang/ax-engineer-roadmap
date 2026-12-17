from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

CASE_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = CASE_ROOT / "pipeline/run_pipeline.py"
SPEC = importlib.util.spec_from_file_location("beauty_voc_pipeline", MODULE_PATH)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pipeline)


class PipelineTest(unittest.TestCase):
    def test_normalize_text_is_stable_for_case_and_punctuation(self) -> None:
        self.assertEqual(
            pipeline.normalize_text("  Delivery, DELAYED!!  "),
            "delivery delayed",
        )

    def test_invalid_and_duplicate_records_are_not_classified(self) -> None:
        records = pipeline.read_jsonl(pipeline.DEFAULT_INPUT)
        processed = {
            record["source_id"]: record
            for record in pipeline.process_records(records)
        }
        self.assertEqual(processed["voc-002"]["status"], "duplicate")
        self.assertEqual(processed["voc-002"]["duplicate_of"], "voc-001")
        self.assertEqual(processed["voc-005"]["status"], "invalid")
        self.assertIsNone(processed["voc-005"]["topic"])
        self.assertEqual(processed["voc-016"]["status"], "invalid")

    def test_safety_and_missing_fields_enter_review_queue(self) -> None:
        records = pipeline.read_jsonl(pipeline.DEFAULT_INPUT)
        processed = {
            record["source_id"]: record
            for record in pipeline.process_records(records)
        }
        self.assertTrue(processed["voc-003"]["safety_flag"])
        self.assertEqual(processed["voc-003"]["status"], "review_required")
        self.assertIn("missing:product_id", processed["voc-006"]["warnings"])
        self.assertIn("missing:published_at", processed["voc-010"]["warnings"])

    def test_fixture_matches_all_expected_outcomes(self) -> None:
        records = pipeline.read_jsonl(pipeline.DEFAULT_INPUT)
        expected = pipeline.read_jsonl(pipeline.DEFAULT_EXPECTED)
        processed = pipeline.process_records(records)
        evaluation = pipeline.evaluate(processed, expected)
        self.assertTrue(evaluation["all_expectations_passed"])
        self.assertEqual(evaluation["metrics"]["record_exact_match"], 1.0)
        self.assertEqual(evaluation["metrics"]["traceability_rate"], 1.0)

    def test_run_writes_reproducible_result_set(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)
            summary = pipeline.run(
                pipeline.DEFAULT_INPUT,
                pipeline.DEFAULT_EXPECTED,
                output,
            )
            self.assertTrue(summary["evaluation_passed"])
            self.assertEqual(summary["input_count"], 16)
            self.assertTrue((output / "dashboard.html").exists())
            self.assertTrue((output / "run-manifest.json").exists())
            manifest = json.loads(
                (output / "run-manifest.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                [item["path"] for item in manifest["generated_outputs"]],
                [f"output/{name}" for name in pipeline.GENERATED_OUTPUT_NAMES],
            )
            self.assertEqual(manifest["presentation_assets"], [])
            self.assertNotIn(
                "dashboard.png",
                {item["path"] for item in manifest["generated_outputs"]},
            )
            self.assertIn(
                "실행 결과를 원문까지 추적합니다.",
                (output / "dashboard.html").read_text(encoding="utf-8"),
            )

    def test_stale_and_incomplete_records_are_excluded_from_active_proposals(self) -> None:
        records = pipeline.read_jsonl(pipeline.DEFAULT_INPUT)
        processed = pipeline.process_records(records)
        proposals = {p["proposal_id"]: p for p in pipeline.build_proposals(processed)}

        # voc-009 (stale 2022) must not combine with voc-014 to trigger proposal-delivery
        self.assertNotIn("proposal-delivery", proposals)
        self.assertEqual(
            set(proposals.keys()),
            {"proposal-irritation", "proposal-packaging", "proposal-scent"},
        )
        # voc-006 (missing:product_id) and voc-010 (missing:published_at) must not enter proposal-packaging
        self.assertEqual(
            proposals["proposal-packaging"]["evidence_refs"],
            ["voc-001", "voc-013"],
        )

    def test_invalid_metadata_record_preserves_safety_flag_in_review_queue(self) -> None:
        adverse_invalid = {
            "source_id": "voc-901",
            "source_type": "synthetic",
            "source_url": "",  # missing required metadata
            "captured_at": "2026-07-30T10:15:00+09:00",
            "published_at": "2026-07-29T10:00:00+09:00",
            "market": "US",
            "channel": "support",
            "product_id": "cream-b",
            "language": "en",
            "text_original": "My face broke out in a rash and burning sensation after applying.",
        }
        processed = pipeline.process_records([adverse_invalid])
        self.assertEqual(processed[0]["status"], "invalid")
        self.assertTrue(processed[0]["safety_flag"])
        self.assertIn("safety_review_required", processed[0]["warnings"])

        queue = pipeline.build_review_queue(processed)
        self.assertEqual(len(queue), 1)
        self.assertTrue(queue[0]["safety_flag"])
        self.assertEqual(queue[0]["next_action"], "safety_review_and_correct_input")

    def test_boundary_aware_topic_matching_and_safety_negation(self) -> None:
        # Short ambiguous tokens must not false-positive inside larger words
        for text in ("피부에 별 영향이 없어요.", "배송 방향이 달라요.", "제 취향은 아니네요."):
            self.assertNotEqual(
                pipeline.classify_topic(pipeline.normalize_text(text)),
                "scent",
                msg=f"False positive scent on: {text}",
            )
        self.assertEqual(
            pipeline.classify_topic(pipeline.normalize_text("향이 너무 강해서 쓰기 어려워요.")),
            "scent",
        )
        self.assertNotEqual(
            pipeline.classify_topic(pipeline.normalize_text("Loved the unboxing experience!")),
            "packaging",
        )
        self.assertEqual(
            pipeline.classify_topic(pipeline.normalize_text("The box arrived torn.")),
            "packaging",
        )

        # Negated safety phrases must not false-positive safety_flag
        for safe_text in (
            "No rash or irritation at all, very gentle!",
            "I experienced no burning sensation.",
            "피부에 발진 없고 순해요.",
            "눈에 들어가도 따갑지 않아요.",
            "자극 없이 부드럽게 발려요.",
        ):
            norm = pipeline.normalize_text(safe_text)
            self.assertFalse(
                pipeline.detect_safety_signal(norm),
                msg=f"False positive safety_flag on: {safe_text}",
            )
            self.assertNotEqual(pipeline.classify_topic(norm), "irritation")

        # Partial negation alongside real adverse event MUST still flag safety
        mixed_norm = pipeline.normalize_text("No rash on my cheeks, but burning around my eyes.")
        self.assertTrue(pipeline.detect_safety_signal(mixed_norm))

    def test_validate_record_enforces_schema_id_extra_fields_and_product_id(self) -> None:
        base_valid = {
            "source_id": "voc-123",
            "source_type": "synthetic",
            "source_url": "https://example.invalid/voc/voc-123",
            "captured_at": "2026-07-30T09:00:00+09:00",
            "published_at": "2026-07-29T09:00:00+09:00",
            "market": "KR",
            "channel": "review",
            "product_id": "serum-a",
            "language": "ko",
            "text_original": "배송이 빨라요.",
        }
        self.assertEqual(pipeline.validate_record(base_valid), [])

        bad_id = {**base_valid, "source_id": "review-123"}
        self.assertIn("invalid:source_id", pipeline.validate_record(bad_id))

        extra_field = {**base_valid, "unexpected_key": "injected"}
        self.assertIn("unknown_field:unexpected_key", pipeline.validate_record(extra_field))

        empty_product = {**base_valid, "product_id": ""}
        self.assertIn("invalid:product_id", pipeline.validate_record(empty_product))

    def test_verify_committed_artifacts_passes(self) -> None:
        result = pipeline.verify_committed_artifacts()
        self.assertTrue(result["verified"])
        self.assertTrue(result["evaluation_passed"])


if __name__ == "__main__":
    unittest.main()
