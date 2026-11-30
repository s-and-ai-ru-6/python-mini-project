#!/usr/bin/env python3
"""Focused test runner for Task R26-T057 (utilities/Pathfinding-Visualizer/Pathfinding-Visualizer.py).

Verifies clear_screen precondition anchors, smallest valid input, ordinary inputs,
and executes the documentation example while checking displayed output.
Records inputs, expected versus actual results, tool versions, command, and test count.
Exits non-zero on assertion error.
"""

import doctest
import importlib.util
import json
import os
import sys
import unittest
from unittest.mock import patch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))
TARGET_FILE = os.path.join(BASE_DIR, "utilities", "Pathfinding-Visualizer", "Pathfinding-Visualizer.py")

spec = importlib.util.spec_from_file_location("pathfinding_visualizer", TARGET_FILE)
pv_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pv_mod)


def run_checks():
    test_records = []

    # 1. Preconditions and data anchors check
    # Source line 14: neighbors = []
    # Source line 22: rows, cols = len(grid), len(grid[0])
    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        source_code = f.read()

    assert "neighbors = []" in source_code, "Anchor 'neighbors = []' missing"
    assert "rows, cols = len(grid), len(grid[0])" in source_code, "Anchor 'rows, cols' missing"
    test_records.append({
        "name": "preconditions_anchor",
        "anchors": {
            "source_line_14": "neighbors = []",
            "source_line_22": "rows, cols = len(grid), len(grid[0])"
        },
        "passed": True
    })

    # 2. Smallest valid input: zero arguments
    with patch.object(pv_mod.os, "system") as mock_sys:
        mock_sys.return_value = 0
        ret = pv_mod.clear_screen()
        expected_cmd = "cls" if os.name == "nt" else "clear"
        assert ret is None, f"Expected return None, got {ret}"
        mock_sys.assert_called_once_with(expected_cmd)
        test_records.append({
            "name": "smallest_valid_input",
            "input": "()",
            "expected_call": expected_cmd,
            "actual_call": mock_sys.call_args[0][0],
            "return_value": ret,
            "passed": True
        })

    # 3. Ordinary input: posix
    with patch.object(pv_mod.os, "name", "posix"):
        with patch.object(pv_mod.os, "system") as mock_sys:
            mock_sys.return_value = 0
            ret = pv_mod.clear_screen()
            assert ret is None
            mock_sys.assert_called_once_with("clear")
            test_records.append({
                "name": "ordinary_input_posix",
                "os_name": "posix",
                "expected_call": "clear",
                "actual_call": mock_sys.call_args[0][0],
                "passed": True
            })

    # 4. Ordinary input: windows nt
    with patch.object(pv_mod.os, "name", "nt"):
        with patch.object(pv_mod.os, "system") as mock_sys:
            mock_sys.return_value = 0
            ret = pv_mod.clear_screen()
            assert ret is None
            mock_sys.assert_called_once_with("cls")
            test_records.append({
                "name": "ordinary_input_windows",
                "os_name": "nt",
                "expected_call": "cls",
                "actual_call": mock_sys.call_args[0][0],
                "passed": True
            })

    # 5. Executable documentation example check
    finder = doctest.DocTestFinder()
    runner = doctest.DocTestRunner(verbose=False)
    doctests = finder.find(pv_mod.clear_screen, name="clear_screen", globs=pv_mod.__dict__)
    assert len(doctests) > 0, "No doctest found in clear_screen"
    for dt in doctests:
        runner.run(dt)
    assert runner.failures == 0, f"Doctest runner reported {runner.failures} failure(s)"
    test_records.append({
        "name": "documentation_example_executed",
        "doctest_count": len(doctests),
        "failures": runner.failures,
        "passed": True
    })

    # 6. Native unittest discovery
    suite = unittest.defaultTestLoader.discover(
        start_dir=os.path.join(BASE_DIR, "tests"),
        pattern="test_pathfinding_visualizer.py"
    )
    test_runner = unittest.TextTestRunner(verbosity=1)
    result = test_runner.run(suite)
    assert result.wasSuccessful(), f"Native unittest failed: {result.errors} {result.failures}"

    total_test_count = len(test_records) + result.testsRun
    actual_command = f"{sys.executable} work/R26-T057/check.py"

    report = {
        "task": "R26-T057",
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
