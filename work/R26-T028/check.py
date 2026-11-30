#!/usr/bin/env python3
"""Focused check runner for R26-T028 (utilities/Leap-Year-Calendar/main.py)."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
CALENDAR_DIR = REPO_ROOT / "utilities" / "Leap-Year-Calendar"

if str(CALENDAR_DIR) not in sys.path:
    sys.path.insert(0, str(CALENDAR_DIR))

import main as calendar_main  # noqa: E402


def run_unittest_discovery() -> dict:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "utilities/Leap-Year-Calendar",
        "-p",
        "test_*.py",
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.stdout:
        print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)
    if proc.returncode != 0:
        raise RuntimeError(f"unittest discovery failed with exit code {proc.returncode}")

    match = re.search(r"Ran\s+(\d+)\s+test", proc.stderr)
    test_count = int(match.group(1)) if match else 0
    if test_count <= 0:
        raise RuntimeError(f"Expected nonzero test count, got {test_count}")

    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "test_count": test_count,
    }


def verify_cases() -> list[dict]:
    cases = []

    for year, expected in [(1900, False), (2000, True), (2024, True), (2023, False)]:
        actual = calendar_main.is_leap_year(year)
        assert actual is expected, f"is_leap_year({year})={actual} != {expected}"
        cases.append({
            "case": f"is_leap_year_{year}",
            "input": {"year": year},
            "expected": expected,
            "actual": actual,
            "passed": True,
        })

    for year, month, expected in [(2024, 2, 29), (2023, 2, 28)]:
        actual = calendar_main.days_in_month(year, month)
        assert actual == expected, f"days_in_month({year}, {month})={actual} != {expected}"
        cases.append({
            "case": f"days_in_month_{year}_{month:02d}",
            "input": {"year": year, "month": month},
            "expected": expected,
            "actual": actual,
            "passed": True,
        })

    # Verify actionable error and untouched caller file on failure
    with tempfile.TemporaryDirectory() as tmpdir:
        existing = Path(tmpdir) / "existing.json"
        original_content = '{"intact": true}\n'
        existing.write_text(original_content, encoding="utf-8")
        try:
            calendar_main.write_month_report(2024, 13, existing)
            raise AssertionError("Expected ValueError for month=13")
        except ValueError as exc:
            assert existing.read_text(encoding="utf-8") == original_content
            cases.append({
                "case": "invalid_month_leaves_file_intact",
                "input": {"year": 2024, "month": 13},
                "expected": {"exception": "ValueError", "file_intact": True},
                "actual": {
                    "exception": type(exc).__name__,
                    "message": str(exc),
                    "file_intact": existing.read_text(encoding="utf-8") == original_content,
                },
                "passed": True,
            })

    return cases


def main() -> int:
    unittest_result = run_unittest_discovery()
    cases = verify_cases()

    output = {
        "task": "R26-T028",
        "module": "utilities/Leap-Year-Calendar/main.py",
        "unittest": unittest_result,
        "tool_versions": {
            "python": sys.version.split()[0],
        },
        "cases": cases,
    }

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    results_path = WORK_DIR / "results.json"
    results_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Saved results to {results_path} ({unittest_result['test_count']} unittest tests passed).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        sys.exit(1)
