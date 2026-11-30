#!/usr/bin/env python3
"""Focused check runner for R26-T033 (utilities/GPA-Calculator/main.py)."""

import json
import math
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
GPA_DIR = REPO_ROOT / "utilities" / "GPA-Calculator"

if str(GPA_DIR) not in sys.path:
    sys.path.insert(0, str(GPA_DIR))

import main as gpa_main  # noqa: E402


def run_unittest_discovery() -> dict:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "utilities/GPA-Calculator",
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

    # 1. Core example: A=4 for 3 credits and B=3 for 1 credit -> 3.75
    grade_points = {"A": 4.0, "B": 3.0}
    courses = [("A", 3), ("B", 1)]
    primary = gpa_main.calculate_weighted_gpa(courses, grade_points=grade_points)
    secondary = gpa_main.calculate_gpa_normalized_weights(courses, grade_points=grade_points)
    assert math.isclose(primary, 3.75, rel_tol=1e-12, abs_tol=1e-12)
    assert math.isclose(primary, secondary, rel_tol=1e-12, abs_tol=1e-12)
    cases.append({
        "case": "prompt_example_A3_B1",
        "input": {"courses": courses, "grade_points": grade_points},
        "expected": 3.75,
        "actual_primary": primary,
        "actual_secondary_normalized_weights": secondary,
        "passed": True,
    })

    # 2. Zero total credits rejected
    try:
        gpa_main.calculate_weighted_gpa([("A", 0), ("B", 0)], grade_points=grade_points)
        raise AssertionError("Expected ValueError for zero total credits")
    except ValueError as exc:
        cases.append({
            "case": "zero_total_credits_rejected",
            "input": {"courses": [("A", 0), ("B", 0)], "grade_points": grade_points},
            "expected": {"exception": "ValueError"},
            "actual": {"exception": type(exc).__name__, "message": str(exc)},
            "passed": True,
        })

    # 3. Unknown grade rejected
    try:
        gpa_main.calculate_weighted_gpa([("A", 3), ("Z", 1)], grade_points=grade_points)
        raise AssertionError("Expected ValueError for unknown grade")
    except ValueError as exc:
        cases.append({
            "case": "unknown_grade_rejected",
            "input": {"courses": [("A", 3), ("Z", 1)], "grade_points": grade_points},
            "expected": {"exception": "ValueError"},
            "actual": {"exception": type(exc).__name__, "message": str(exc)},
            "passed": True,
        })

    return cases


def main() -> int:
    unittest_result = run_unittest_discovery()
    cases = verify_cases()

    output = {
        "task": "R26-T033",
        "module": "utilities/GPA-Calculator/main.py",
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
