#!/usr/bin/env python3
"""Focused test runner for Task R26-T056 (games/Blackjack-21/suits.py).

Verifies get_heart_points precondition anchors, smallest valid input, and ordinary input.
Records inputs, expected versus actual results, tool versions, command, and test count.
Propagates failures and exits non-zero on assertion error.
"""

import json
import math
import os
import sys
import unittest
from unittest.mock import patch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))
MODULE_DIR = os.path.join(BASE_DIR, "games", "Blackjack-21")
if MODULE_DIR not in sys.path:
    sys.path.insert(0, MODULE_DIR)

import suits

def independent_heart_points(cx, cy, scale, invert=False):
    pts = []
    for i in range(360):
        t = math.radians(i)
        x = 16 * (math.sin(t) ** 3)
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        if invert:
            pts.append((cx + x * scale, cy + y * scale))
        else:
            pts.append((cx + x * scale, cy - y * scale))
    return pts


def run_checks():
    test_records = []
    
    # Preconditions anchor check
    # Source line 5: SUIT_CACHE = {}
    # Source line 9: points = []
    assert isinstance(suits.SUIT_CACHE, dict), "Precondition anchor SUIT_CACHE missing"
    assert suits.SUIT_CACHE == {}, "Precondition anchor SUIT_CACHE not empty"
    test_records.append({
        "name": "preconditions_anchor",
        "anchors": {
            "source_line_5": "SUIT_CACHE = {}",
            "source_line_9": "points = []"
        },
        "passed": True
    })

    # Smallest valid input
    input_smallest = {"cx": 0, "cy": 0, "scale": 0, "invert": False}
    actual_smallest = suits.get_heart_points(0, 0, 0, invert=False)
    expected_smallest = [(0.0, 0.0)] * 360
    assert len(actual_smallest) == 360, f"Expected 360 points, got {len(actual_smallest)}"
    assert actual_smallest == expected_smallest, "Smallest valid input points mismatch"
    test_records.append({
        "name": "smallest_valid_input",
        "inputs": input_smallest,
        "expected_count": 360,
        "actual_count": len(actual_smallest),
        "sample_expected": expected_smallest[:2],
        "sample_actual": actual_smallest[:2],
        "passed": True
    })

    # Ordinary input 1: invert=False
    input_ord1 = {"cx": 100, "cy": 100, "scale": 1, "invert": False}
    actual_ord1 = suits.get_heart_points(100, 100, 1, invert=False)
    expected_ord1 = independent_heart_points(100, 100, 1, invert=False)
    assert len(actual_ord1) == 360, f"Expected 360 points, got {len(actual_ord1)}"
    assert actual_ord1 == expected_ord1, "Ordinary input (invert=False) points mismatch"
    test_records.append({
        "name": "ordinary_input_standard",
        "inputs": input_ord1,
        "expected_cardinals": {
            "0": expected_ord1[0],
            "90": expected_ord1[90],
            "180": expected_ord1[180],
            "270": expected_ord1[270]
        },
        "actual_cardinals": {
            "0": actual_ord1[0],
            "90": actual_ord1[90],
            "180": actual_ord1[180],
            "270": actual_ord1[270]
        },
        "passed": True
    })

    # Ordinary input 2: invert=True
    input_ord2 = {"cx": 100, "cy": 100, "scale": 1, "invert": True}
    actual_ord2 = suits.get_heart_points(100, 100, 1, invert=True)
    expected_ord2 = independent_heart_points(100, 100, 1, invert=True)
    assert len(actual_ord2) == 360, f"Expected 360 points, got {len(actual_ord2)}"
    assert actual_ord2 == expected_ord2, "Ordinary input (invert=True) points mismatch"
    test_records.append({
        "name": "ordinary_input_inverted",
        "inputs": input_ord2,
        "sample_expected": [expected_ord2[0], expected_ord2[180]],
        "sample_actual": [actual_ord2[0], actual_ord2[180]],
        "passed": True
    })

    # Native test runner integration (unittest)
    suite = unittest.defaultTestLoader.discover(
        start_dir=os.path.join(BASE_DIR, "tests"),
        pattern="test_suits.py"
    )
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    assert result.wasSuccessful(), f"Native unittest failed: {result.errors} {result.failures}"
    
    total_test_count = len(test_records) + result.testsRun
    actual_command = f"{sys.executable} work/R26-T056/check.py"
    
    report = {
        "task": "R26-T056",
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
