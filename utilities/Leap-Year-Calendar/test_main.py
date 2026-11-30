import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import main as calendar_main  # noqa: E402


class TestLeapYearCalendar(unittest.TestCase):
    def test_gregorian_leap_year_rules(self):
        self.assertFalse(calendar_main.is_leap_year(1900))
        self.assertTrue(calendar_main.is_leap_year(2000))
        self.assertTrue(calendar_main.is_leap_year(2024))
        self.assertFalse(calendar_main.is_leap_year(2023))

    def test_days_in_month_february_and_all_months(self):
        self.assertEqual(calendar_main.days_in_month(2024, 2), 29)
        self.assertEqual(calendar_main.days_in_month(2023, 2), 28)
        self.assertEqual(calendar_main.days_in_month(1900, 2), 28)
        self.assertEqual(calendar_main.days_in_month(2000, 2), 29)
        self.assertEqual(calendar_main.days_in_month(2024, 1), 31)
        self.assertEqual(calendar_main.days_in_month(2024, 4), 30)
        self.assertEqual(calendar_main.days_in_month(2024, 12), 31)

    def test_actionable_errors_for_invalid_year_and_month(self):
        with self.assertRaises(ValueError) as year_ctx:
            calendar_main.is_leap_year(0)
        self.assertIn("year >= 1", str(year_ctx.exception))
        self.assertIn("0", str(year_ctx.exception))

        with self.assertRaises(ValueError) as month_ctx:
            calendar_main.days_in_month(2024, 13)
        self.assertIn("1 (January) to 12 (December)", str(month_ctx.exception))
        self.assertIn("13", str(month_ctx.exception))

        with self.assertRaises(TypeError) as bool_ctx:
            calendar_main.is_leap_year(True)
        self.assertIn("integer year >= 1", str(bool_ctx.exception))

    def test_failure_leaves_caller_data_and_files_intact(self):
        # Caller list remains untouched on invalid lookup
        history = [{"year": 2024, "month": 2, "is_leap_year": True, "days_in_month": 29}]
        snapshot = list(history)
        with self.assertRaises(ValueError):
            calendar_main.record_month_lookup(2024, 13, history)
        self.assertEqual(history, snapshot)

        # Existing file remains untouched and missing file is not created on invalid lookup
        with tempfile.TemporaryDirectory() as tmpdir:
            existing = Path(tmpdir) / "existing.json"
            original_content = '{"preserved": true}\n'
            existing.write_text(original_content, encoding="utf-8")

            with self.assertRaises(ValueError):
                calendar_main.write_month_report(0, 2, existing)
            self.assertEqual(existing.read_text(encoding="utf-8"), original_content)

            missing = Path(tmpdir) / "should_not_exist.json"
            with self.assertRaises(ValueError):
                calendar_main.write_month_report(2024, 0, missing)
            self.assertFalse(missing.exists())

    def test_cli_runs_under_main_guard(self):
        proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "main.py"), "--year", "2024", "--month", "2"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("29 days", proc.stdout)


if __name__ == "__main__":
    unittest.main()
