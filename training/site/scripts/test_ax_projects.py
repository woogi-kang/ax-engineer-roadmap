"""Run the downloadable examples in isolation, using only the standard library."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


AX = Path(__file__).resolve().parents[1] / "public" / "ax"


def run_example(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=script.parent,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
    )


class ProjectTests(unittest.TestCase):
    def test_intranet_permissions_and_dates(self):
        result = run_example(AX / "intranet/intranet.py", "--check")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("8/8 통과", result.stdout)

    def test_support_threshold(self):
        result = run_example(AX / "support/evaluate.py", "--threshold", "95")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("사내 | 모델 대상 13 | 자동 안내 8 | 검토 12 | 오안내 0 | 담당자 36분", result.stdout)

    def test_report_is_idempotent_and_preserves_existing_edits(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("orders.csv", "report.py"):
                shutil.copyfile(AX / "report" / name, Path(folder) / name)
            script = Path(folder) / "report.py"
            day = "2026-12-01"
            first = run_example(script, day)
            self.assertEqual(first.returncode, 0, first.stderr)
            report = Path(folder) / f"sales-{day}.txt"
            self.assertIn("결제 4건 · 합계 46,000원", report.read_text(encoding="utf-8"))
            repeat = run_example(script, day)
            self.assertEqual(repeat.returncode, 0, repeat.stderr)
            self.assertIn("변경 없음", repeat.stdout)
            report.write_text("manual edit", encoding="utf-8")
            conflict = run_example(script, day)
            self.assertNotEqual(conflict.returncode, 0)
            self.assertEqual(report.read_text(encoding="utf-8"), "manual edit")


if __name__ == "__main__":
    unittest.main()
