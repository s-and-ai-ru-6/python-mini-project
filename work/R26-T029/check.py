#!/usr/bin/env python3
"""Focused correctness and scaling runner for R26-T029 (generate_fibonacci)."""

import importlib.util
import json
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "math" / "Fibonacci-Series" / "Fibonacci-Series.py"
TEST_FILE = REPO_ROOT / "tests" / "test_fibonacci_series.py"
PYPROJECT_FILE = REPO_ROOT / "pyproject.toml"


def resolve_python_executable() -> Path:
    venv_python = REPO_ROOT / ".venv" / "bin" / "python"
    if venv_python.exists():
        return venv_python
    return Path(sys.executable)


def run_focused_pytest(python_exe: Path) -> dict:
    cmd = [
        str(python_exe),
        "-m",
        "pytest",
        "-c",
        str(PYPROJECT_FILE),
        str(TEST_FILE),
        "-v",
        "--tb=short",
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    print(proc.stdout, end="")
    if proc.stderr:
        print(proc.stderr, end="", file=sys.stderr)
    if proc.returncode != 0:
        raise RuntimeError(f"Focused pytest failed with exit code {proc.returncode}")

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    passed_count = int(match.group(1)) if match else 0
    if passed_count <= 0:
        raise RuntimeError(f"Expected nonzero passed test count, got {passed_count}")

    return {
        "command": " ".join(cmd),
        "returncode": proc.returncode,
        "passed_count": passed_count,
    }


def load_fibonacci_module():
    spec = importlib.util.spec_from_file_location("fibonacci_series_mod", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"turtle": MagicMock()}):
        spec.loader.exec_module(module)
    return module


def verify_fixtures(mod) -> list[dict]:
    fixtures = [
        (0, []),
        (1, [1]),
        (2, [1, 1]),
        (5, [1, 1, 2, 3, 5]),
        (10, [1, 1, 2, 3, 5, 8, 13, 21, 34, 55]),
    ]
    results = []
    for n, expected in fixtures:
        actual = mod.generate_fibonacci(n)
        assert actual == expected, f"generate_fibonacci({n})={actual} != {expected}"
        results.append({
            "term_count": n,
            "expected": expected,
            "actual": actual,
            "passed": True,
        })
    return results


def measure_scaling(mod) -> list[dict]:
    sizes = [500, 2000, 8000]
    repetitions = 5
    measurements = []

    for n in sizes:
        timings_ns = []
        outputs = []
        for _ in range(repetitions):
            term_input = int(n)  # fresh input per repetition
            start_ns = time.perf_counter_ns()
            seq = mod.generate_fibonacci(term_input)
            elapsed_ns = time.perf_counter_ns() - start_ns
            timings_ns.append(elapsed_ns)
            outputs.append(seq)

        # Verify correctness outside the timed interval
        for seq in outputs:
            assert len(seq) == n, f"Expected length {n}, got {len(seq)}"
            assert seq[0] == 1 and seq[1] == 1
            for i in range(2, n):
                assert seq[i] == seq[i - 1] + seq[i - 2]

        min_ns = min(timings_ns)
        max_ns = max(timings_ns)
        measurements.append({
            "input_size_n": n,
            "repetitions": repetitions,
            "operation_count_additions": max(0, n - 2),
            "timings_ns": timings_ns,
            "median_ns": statistics.median(timings_ns),
            "min_ns": min_ns,
            "max_ns": max_ns,
            "range_ns": max_ns - min_ns,
            "correctness_passed": True,
        })

    return measurements


def main() -> int:
    python_exe = resolve_python_executable()
    pytest_summary = run_focused_pytest(python_exe)
    mod = load_fibonacci_module()
    fixture_results = verify_fixtures(mod)
    scaling_results = measure_scaling(mod)

    pytest_ver_proc = subprocess.run(
        [str(python_exe), "-m", "pytest", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )

    output = {
        "task": "R26-T029",
        "module": str(MODULE_PATH.relative_to(REPO_ROOT)),
        "function": "generate_fibonacci",
        "input_size_variable": "n = term_count",
        "complexity_statement": (
            "Worst-case operation count is O(n) additions and list appends (exact count: max(0, n - 2)). "
            "Because Python arbitrary-precision integers grow linearly in bit-length with n, "
            "worst-case bit-level time complexity is O(n^2) for large n, whereas small-n wall-clock "
            "timings reflect both loop overhead and big-int growth."
        ),
        "pytest": pytest_summary,
        "tool_versions": {
            "python": sys.version.split()[0],
            "pytest": pytest_ver_proc.stdout.strip(),
        },
        "fixtures": fixture_results,
        "scaling": scaling_results,
    }

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    results_path = WORK_DIR / "results.json"
    results_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(f"Saved results to {results_path} ({pytest_summary['passed_count']} pytest tests passed).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Check failed: {exc}", file=sys.stderr)
        sys.exit(1)
