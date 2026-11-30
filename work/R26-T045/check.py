"""Focused verification runner for R26-T045 (games/Sudoku-Game/Sudoku-Game.py::print_header)."""

from __future__ import annotations

import copy
import importlib
import io
import json
import os
import platform
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_ROOT))

EXPECTED_HEADER = (
    "\n\033[95m══════════════════════════════════════════════════════════\033[0m\n"
    "        🧩  \033[1m\033[96mSUDOKU GAME & BACKTRACKING SOLVER\033[0m  🧩\n"
    "\033[95m══════════════════════════════════════════════════════════\033[0m\n"
)

PRECONDITIONS = {
    "print_header_signature_and_constants": (
        "games/Sudoku-Game/Sudoku-Game.py:L33-L46 "
        "(ANSI constants MAGENTA/BOLD/CYAN/RESET; stream=None defaults to sys.stdout)"
    ),
    "is_valid_3x3_box_origin": (
        "games/Sudoku-Game/Sudoku-Game.py:L90 "
        "(`start_r, start_c = 3 * (r // 3), 3 * (c // 3)`)"
    ),
    "solve_empty_cells_list": (
        "games/Sudoku-Game/Sudoku-Game.py:L116 "
        "(`empty_cells = []`)"
    ),
}


def load_fresh_sudoku_module():
    """Import games.Sudoku-Game.Sudoku-Game in a fresh isolated module state."""
    mod_name = "games.Sudoku-Game.Sudoku-Game"
    sys.modules.pop(mod_name, None)
    return importlib.import_module(mod_name)


def main() -> int:
    # 1. Smallest valid input: print_header() with default stream=None -> sys.stdout (twice in fresh state)
    mod1 = load_fresh_sudoku_module()
    buf_default_1 = io.StringIO()
    with redirect_stdout(buf_default_1):
        ret_1 = mod1.print_header()
    assert ret_1 is None, f"Expected None, got {ret_1!r}"
    assert buf_default_1.getvalue() == EXPECTED_HEADER, "First default print_header() mismatch"

    mod2 = load_fresh_sudoku_module()
    buf_default_2 = io.StringIO()
    with redirect_stdout(buf_default_2):
        ret_2 = mod2.print_header()
    assert ret_2 is None, f"Expected None, got {ret_2!r}"
    assert buf_default_2.getvalue() == EXPECTED_HEADER, "Second default print_header() mismatch"

    # 2. Ordinary input: explicit stream=StringIO() after another valid input (board solve + another stream)
    other_stream = io.StringIO()
    mod2.print_header(stream=other_stream)
    assert other_stream.getvalue() == EXPECTED_HEADER

    solved_grid = [
        [5, 3, 4, 6, 7, 8, 9, 1, 2],
        [6, 7, 2, 1, 9, 5, 3, 4, 8],
        [1, 9, 8, 3, 4, 2, 5, 6, 7],
        [8, 5, 9, 7, 6, 1, 4, 2, 3],
        [4, 2, 6, 8, 5, 3, 7, 9, 1],
        [7, 1, 3, 9, 2, 4, 8, 5, 6],
        [9, 6, 1, 5, 3, 7, 2, 8, 4],
        [2, 8, 7, 4, 1, 9, 6, 3, 5],
        [3, 4, 5, 2, 8, 6, 1, 7, 9],
    ]
    one_blank = copy.deepcopy(solved_grid)
    one_blank[8][8] = 0
    assert not mod2.is_valid(one_blank, 8, 8, 2), "3x3 box collision should be rejected"
    assert mod2.is_valid(one_blank, 8, 8, 9), "9 should be valid at (8, 8)"
    assert mod2.solve_sudoku_backtracking(one_blank) is True
    assert one_blank == solved_grid

    stdout_guard = io.StringIO()
    buf_isolated = io.StringIO()
    with redirect_stdout(stdout_guard):
        ret_3 = mod2.print_header(stream=buf_isolated)
    assert ret_3 is None
    assert stdout_guard.getvalue() == "", "Injected stream leaked to sys.stdout"
    assert buf_isolated.getvalue() == EXPECTED_HEADER, "Post-input print_header(stream=...) mismatch"

    # 3. Native focused pytest run
    pytest_cmd = [sys.executable, "-m", "pytest", "tests/test_sudoku_solver.py", "-v"]
    env = os.environ.copy()
    env.update({"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy", "MPLBACKEND": "Agg"})
    proc = subprocess.run(pytest_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero passed test count, got output:\n{proc.stdout}"

    # Collect tool versions
    pytest_ver = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True
    ).stdout.strip()

    evidence = {
        "task_id": "R26-T045",
        "target": "games/Sudoku-Game/Sudoku-Game.py::print_header",
        "preconditions": PRECONDITIONS,
        "external_dependencies": [
            "sys.stdout (isolated via optional stream: Optional[TextIO] = None)",
            "Module ANSI constants CYAN/BOLD/MAGENTA/RESET (lines 33-39)",
        ],
        "checks": [
            {
                "name": "smallest_valid_input_run_1",
                "input": "print_header() [stream=None]",
                "expected_return": None,
                "actual_return": ret_1,
                "expected_output": EXPECTED_HEADER,
                "actual_output": buf_default_1.getvalue(),
                "passed": buf_default_1.getvalue() == EXPECTED_HEADER,
            },
            {
                "name": "smallest_valid_input_run_2_fresh_state",
                "input": "print_header() [fresh module import]",
                "expected_return": None,
                "actual_return": ret_2,
                "expected_output": EXPECTED_HEADER,
                "actual_output": buf_default_2.getvalue(),
                "passed": buf_default_2.getvalue() == EXPECTED_HEADER,
            },
            {
                "name": "ordinary_input_after_other_runs",
                "input": "print_header(stream=StringIO()) after other stream + solve_sudoku_backtracking",
                "expected_return": None,
                "actual_return": ret_3,
                "expected_output": EXPECTED_HEADER,
                "actual_output": buf_isolated.getvalue(),
                "expected_stdout_leak": "",
                "actual_stdout_leak": stdout_guard.getvalue(),
                "passed": buf_isolated.getvalue() == EXPECTED_HEADER and stdout_guard.getvalue() == "",
            },
        ],
        "native_check": {
            "command": " ".join(pytest_cmd),
            "returncode": proc.returncode,
            "passed_count": test_count,
            "stdout": proc.stdout.strip(),
        },
        "tool_versions": {
            "python": platform.python_version(),
            "pytest": pytest_ver,
        },
    }

    (WORK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"R26-T045 checks PASSED ({test_count} pytest tests passed). Evidence saved to work/R26-T045/evidence.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
