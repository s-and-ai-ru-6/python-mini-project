#!/usr/bin/env python3
"""Focused test runner for Task R26-T058 (math/Pascal-Triangle/Pascal-Triangle.py).

Verifies generate_pascal_triangle precondition anchors, absent-result/failure branch (n <= 0),
smallest positive input (n=1), and ordinary input (n=5).
Records inputs, expected versus actual results, tool versions, command, and test count.
Exits non-zero on assertion error.
"""

import importlib.util
import json
import math
import os
import sys
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))
TARGET_FILE = os.path.join(BASE_DIR, "math", "Pascal-Triangle", "Pascal-Triangle.py")

spec = importlib.util.spec_from_file_location("pascal_triangle", TARGET_FILE)
pt_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt_mod)


def independent_pascal(n: int) -> list[list[int]]:
    if n <= 0:
        return []
    return [[math.comb(r, k) for k in range(r + 1)] for r in range(n)]


def run_checks():
    test_records = []

    # 1. Preconditions and data anchors check
    # Source line 14: triangle = []
    # Source line 17: row = [1]
    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        source_code = f.read()

    assert "triangle = []" in source_code, "Anchor 'triangle = []' missing"
    assert "row = [1]" in source_code, "Anchor 'row = [1]' missing"
    test_records.append({
        "name": "preconditions_anchor",
        "anchors": {
            "source_line_14": "triangle = []",
            "source_line_17": "row = [1]"
        },
        "passed": True
    })

    # 2. Smallest valid absent-result input: n = 0
    actual_zero = pt_mod.generate_pascal_triangle(0)
    expected_zero = []
    assert actual_zero == expected_zero, f"Expected {expected_zero}, got {actual_zero}"
    test_records.append({
        "name": "absent_result_smallest_input_zero",
        "input": {"n": 0},
        "expected": expected_zero,
        "actual": actual_zero,
        "passed": True
    })

    # 3. Absent-result negative inputs: n = -1
    actual_neg = pt_mod.generate_pascal_triangle(-1)
    expected_neg = []
    assert actual_neg == expected_neg, f"Expected {expected_neg}, got {actual_neg}"
    test_records.append({
        "name": "absent_result_negative_input",
        "input": {"n": -1},
        "expected": expected_neg,
        "actual": actual_neg,
        "passed": True
    })

    # 4. Smallest positive input: n = 1
    actual_one = pt_mod.generate_pascal_triangle(1)
    expected_one = [[1]]
    assert actual_one == expected_one, f"Expected {expected_one}, got {actual_one}"
    test_records.append({
        "name": "smallest_positive_input",
        "input": {"n": 1},
        "expected": expected_one,
        "actual": actual_one,
        "passed": True
    })

    # 5. Ordinary input: n = 5
    actual_five = pt_mod.generate_pascal_triangle(5)
    expected_five = [
        [1],
        [1, 1],
        [1, 2, 1],
        [1, 3, 3, 1],
        [1, 4, 6, 4, 1]
    ]
    assert actual_five == expected_five, f"Expected {expected_five}, got {actual_five}"
    assert actual_five == independent_pascal(5), "Mismatch with independent calculation"
    test_records.append({
        "name": "ordinary_input_five",
        "input": {"n": 5},
        "expected": expected_five,
        "actual": actual_five,
        "passed": True
    })

    # 6. Native unittest discovery
    suite = unittest.defaultTestLoader.discover(
        start_dir=os.path.join(BASE_DIR, "tests"),
        pattern="test_pascal_triangle.py"
    )
    test_runner = unittest.TextTestRunner(verbosity=1)
    result = test_runner.run(suite)
    assert result.wasSuccessful(), f"Native unittest failed: {result.errors} {result.failures}"

    total_test_count = len(test_records) + result.testsRun
    actual_command = f"{sys.executable} work/R26-T058/check.py"

    report = {
        "task": "R26-T058",
        "command": actual_command,
        "test_count": total_test_count,
        "tool_versions": {
            "python": sys.version,
            "platform": sys.platform
        },
        "checks": test_records,
        "status": "PASSED"
    }

    report_path = os.path.join(WORK_DIR, "report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"COMMAND: {actual_command}")
    print(f"TEST COUNT: {total_test_count} (all passed)")
    print(f"REPORT SAVED: {report_path}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run_checks())
    except AssertionError as err:
        print(f"CHECK FAILED: {err}", file=sys.stderr)
        sys.exit(1)
