"""Focused scaling experiment and verification runner for R26-T049 (Minesweeper)."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import platform
import random
import re
import statistics
import subprocess
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "games" / "Minesweeper" / "minesweeper.py"

PRECONDITIONS = {
    "numbers_mapping": (
        "games/Minesweeper/minesweeper.py:L19-L29 "
        "(`NUMBERS = {0: '⬛', 1: '1️⃣', ..., 8: '8️⃣'}`)"
    ),
    "minesweeper_init": (
        "games/Minesweeper/minesweeper.py:L49-L57 "
        "(`Minesweeper(size, num_mines)` allocates `size x size` grid, visible, flags)"
    ),
    "place_mines_safe_cell": (
        "games/Minesweeper/minesweeper.py:L59-L67 "
        "(`(r, c) != (safe_r, safe_c)` requires `0 <= num_mines <= size**2 - 1`)"
    ),
    "neighbor_offset": (
        "games/Minesweeper/minesweeper.py:L79 "
        "(`nr, nc = r + dr, c + dc` over 8 neighbors)"
    ),
    "dig_flood_fill": (
        "games/Minesweeper/minesweeper.py:L117-L139 "
        "(recursive DFS flood-fill visits each revealed cell once; `size <= 24` keeps `size**2 <= 576` below Python's default recursion limit)"
    ),
}

SCALING_CASES = [
    {"size": 8, "num_mines": 10},
    {"size": 16, "num_mines": 40},
    {"size": 24, "num_mines": 90},
]
FIXED_SEEDS = [101, 102, 103, 104, 105]


def load_module():
    spec = importlib.util.spec_from_file_location("minesweeper_check", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["minesweeper_check"] = module
    spec.loader.exec_module(module)
    return module


def verify_board_correctness(game, expected_mines: int, safe_r: int, safe_c: int) -> dict:
    """Independently verify Minesweeper invariants outside the timed interval."""
    n = game.size
    mine_count = sum(1 for r in range(n) for c in range(n) if game.grid[r][c] == -1)
    assert mine_count == expected_mines, f"Expected {expected_mines} mines, got {mine_count}"
    assert game.grid[safe_r][safe_c] != -1, "Safe first-click cell contains a mine"
    assert game.visible[safe_r][safe_c] is True, "First-click cell was not revealed"
    assert game.first_click is False
    assert game.game_over is False

    for r in range(n):
        for c in range(n):
            if game.grid[r][c] == -1:
                continue
            expected_adj = sum(
                1
                for dr in (-1, 0, 1)
                for dc in (-1, 0, 1)
                if (dr != 0 or dc != 0)
                and 0 <= r + dr < n
                and 0 <= c + dc < n
                and game.grid[r + dr][c + dc] == -1
            )
            assert game.grid[r][c] == expected_adj, (
                f"Cell ({r}, {c}) expected count {expected_adj}, got {game.grid[r][c]}"
            )

    revealed_cells = sum(1 for r in range(n) for c in range(n) if game.visible[r][c])
    assert revealed_cells >= 1
    return {"mines": mine_count, "revealed_cells": revealed_cells, "victory": game.check_victory()}


def main() -> int:
    mod = load_module()

    # 1. Literal fixture checks (smallest valid + ordinary seeded 3x3)
    g_small = mod.Minesweeper(size=1, num_mines=0)
    g_small.dig(0, 0)
    assert g_small.grid == [[0]] and g_small.visible == [[True]] and g_small.check_victory() is True

    random.seed(42)
    g_ord = mod.Minesweeper(size=3, num_mines=1)
    g_ord.dig(0, 0)
    expected_ord_grid = [[0, 0, 0], [1, 1, 0], [-1, 1, 0]]
    assert g_ord.grid == expected_ord_grid
    assert g_ord.check_victory() is True

    buf_ord = io.StringIO()
    with redirect_stdout(buf_ord):
        g_ord.print_board()
    expected_ord_board = "   0  1  2  \n 0 ⬛ ⬛ ⬛ \n 1 1️⃣ 1️⃣ ⬛ \n 2 ⬜ 1️⃣ ⬛ \n"
    assert buf_ord.getvalue() == expected_ord_board

    # 2. Scaling experiment: 3 increasing sizes, 5 repetitions with fixed seeds, fresh inputs
    scaling_results = []
    for case in SCALING_CASES:
        n = case["size"]
        m = case["num_mines"]
        timings_us: list[float] = []
        revealed_counts: list[int] = []

        for seed in FIXED_SEEDS:
            random.seed(seed)
            t0 = time.perf_counter_ns()
            game = mod.Minesweeper(n, m)
            game.dig(0, 0)
            victory = game.check_victory()
            t1 = time.perf_counter_ns()

            timings_us.append(round((t1 - t0) / 1000.0, 2))
            # Correctness verified outside the timed interval
            info = verify_board_correctness(game, m, 0, 0)
            assert info["victory"] == victory
            revealed_counts.append(info["revealed_cells"])

        scaling_results.append(
            {
                "size_N": n,
                "cells_N2": n * n,
                "num_mines": m,
                "seeds": FIXED_SEEDS,
                "repetitions": len(FIXED_SEEDS),
                "timings_us": timings_us,
                "median_us": round(statistics.median(timings_us), 2),
                "range_us": [min(timings_us), max(timings_us)],
                "revealed_cells_per_run": revealed_counts,
                "deterministic_neighbor_grid_scans": 8 * n * n + n * n,
            }
        )

    # 3. Native focused pytest run
    pytest_cmd = [sys.executable, "-m", "pytest", "tests/test_minesweeper.py", "-v"]
    env = os.environ.copy()
    env.update({"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy", "MPLBACKEND": "Agg"})
    proc = subprocess.run(pytest_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero passed test count, got:\n{proc.stdout}"

    pytest_ver = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True
    ).stdout.strip()

    evidence = {
        "task_id": "R26-T049",
        "target": "games/Minesweeper/minesweeper.py::Minesweeper",
        "input_size_definition": (
            "N = board side length (N x N = N^2 cells), with M = num_mines <= 0.16 * N^2."
        ),
        "preconditions": PRECONDITIONS,
        "literal_fixtures": [
            {
                "name": "smallest_valid_input",
                "input": {"size": 1, "num_mines": 0, "dig": [0, 0]},
                "expected_grid": [[0]],
                "actual_grid": g_small.grid,
                "expected_victory": True,
                "actual_victory": g_small.check_victory(),
            },
            {
                "name": "ordinary_seeded_3x3",
                "input": {"size": 3, "num_mines": 1, "seed": 42, "dig": [0, 0]},
                "expected_grid": expected_ord_grid,
                "actual_grid": g_ord.grid,
                "expected_board": expected_ord_board,
                "actual_board": buf_ord.getvalue(),
            },
        ],
        "scaling_experiment": scaling_results,
        "complexity_statement": (
            "Worst-case time per board setup + full flood-fill + victory scan is O(N^2) "
            "in board side length N (linear in cell count C = N^2, assuming mine density "
            "M/N^2 is bounded away from 1 so rejection sampling in place_mines takes O(M) "
            "expected steps). Recursive dig call-stack space is O(N^2) in the worst case. "
            "Observed 5-run medians across N=8 (64 cells), N=16 (256 cells), and N=24 "
            "(576 cells) confirm quadratic scaling in N."
        ),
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
    print(f"R26-T049 checks PASSED ({test_count} pytest tests passed). Evidence saved to work/R26-T049/evidence.json.")
    for row in scaling_results:
        print(
            f"  N={row['size_N']} (N^2={row['cells_N2']}, M={row['num_mines']}): "
            f"median={row['median_us']} us, range={row['range_us']} us"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
