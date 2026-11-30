#!/usr/bin/env python3
"""Focused check runner for R26-T030 (utilities/Unit-Converter/main.py)."""

import json
import math
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
CONVERTER_DIR = REPO_ROOT / "utilities" / "Unit-Converter"

if str(CONVERTER_DIR) not in sys.path:
    sys.path.insert(0, str(CONVERTER_DIR))

import main as unit_main  # noqa: E402


def run_unittest_discovery() -> dict:
    cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "utilities/Unit-Converter",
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

    for val, from_u, to_u, expected in [
        (0, "C", "F", 32.0),
        (-40, "C", "F", -40.0),
        (1.609344, "km", "mi", 1.0),
    ]:
        actual = unit_main.convert_units(val, from_u, to_u)
        assert math.isclose(actual, expected, abs_tol=unit_main.ROUND_TRIP_TOLERANCE)
        cases.append({
            "case": f"convert_{val}_{from_u}_to_{to_u}",
            "input": {"value": val, "from_unit": from_u, "to_unit": to_u},
            "expected": expected,
            "actual": actual,
            "passed": True,
        })

    # Round-trip check
    mi = unit_main.convert_units(42.195, "km", "mi")
    km_back = unit_main.convert_units(mi, "mi", "km")
    assert math.isclose(km_back, 42.195, abs_tol=unit_main.ROUND_TRIP_TOLERANCE)
    cases.append({
        "case": "round_trip_km_mi",
        "input": {"value": 42.195, "from_unit": "km", "to_unit": "mi"},
        "expected": 42.195,
        "actual": km_back,
        "tolerance": unit_main.ROUND_TRIP_TOLERANCE,
        "passed": True,
    })

    # Unknown unit rejection
    try:
        unit_main.convert_units(10, "K", "C")
        raise AssertionError("Expected ValueError for unknown unit 'K'")
    except ValueError as exc:
        cases.append({
            "case": "unknown_unit_rejected",
            "input": {"value": 10, "from_unit": "K", "to_unit": "C"},
            "expected": {"exception": "ValueError"},
            "actual": {"exception": type(exc).__name__, "message": str(exc)},
            "passed": True,
        })

    return cases


def main() -> int:
    unittest_result = run_unittest_discovery()
    cases = verify_cases()

    output = {
        "task": "R26-T030",
        "module": "utilities/Unit-Converter/main.py",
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
