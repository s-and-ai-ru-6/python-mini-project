import copy
import importlib
import io
import os
import sys
import unittest
from contextlib import redirect_stdout

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

sudoku_module = importlib.import_module("games.Sudoku-Game.Sudoku-Game")
print_header = sudoku_module.print_header
solve_sudoku_backtracking = sudoku_module.solve_sudoku_backtracking
is_valid = sudoku_module.is_valid

# Independently calculated literal output from ANSI constants at
# games/Sudoku-Game/Sudoku-Game.py lines 33-39 and print_header at lines 41-44.
EXPECTED_HEADER_OUTPUT = (
    "\n\033[95m══════════════════════════════════════════════════════════\033[0m\n"
    "        🧩  \033[1m\033[96mSUDOKU GAME & BACKTRACKING SOLVER\033[0m  🧩\n"
    "\033[95m══════════════════════════════════════════════════════════\033[0m\n"
)


class TestSudokuSolver(unittest.TestCase):
    def test_print_header_default_stdout_repeatable(self):
        # Precondition: games/Sudoku-Game/Sudoku-Game.py lines 41-44 accept no required args
        # and write three lines to stdout using constants from lines 33-39.
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            result1 = print_header()
        self.assertIsNone(result1)
        self.assertEqual(buf1.getvalue(), EXPECTED_HEADER_OUTPUT)

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            result2 = print_header()
        self.assertIsNone(result2)
        self.assertEqual(buf2.getvalue(), EXPECTED_HEADER_OUTPUT)
        self.assertEqual(buf1.getvalue(), buf2.getvalue())

    def test_print_header_injected_stream_isolated(self):
        # Ordinary input: explicit stream isolates output from global sys.stdout
        # and repeated/interleaved calls cannot alter subsequent outputs.
        stdout_trap = io.StringIO()
        stream_a = io.StringIO()
        stream_b = io.StringIO()

        with redirect_stdout(stdout_trap):
            self.assertIsNone(print_header(stream=stream_a))
            self.assertIsNone(print_header(stream=stream_b))

        self.assertEqual(stdout_trap.getvalue(), "")
        self.assertEqual(stream_a.getvalue(), EXPECTED_HEADER_OUTPUT)
        self.assertEqual(stream_b.getvalue(), EXPECTED_HEADER_OUTPUT)

    def test_solver_and_box_precondition_isolation(self):
        # Precondition anchors:
        # - Line 88: `start_r, start_c = 3 * (r // 3), 3 * (c // 3)` (3x3 box check in is_valid)
        # - Line 114: `empty_cells = []` (empty-cell collection in solve_sudoku_backtracking)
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
        # Smallest valid grid for solve_sudoku_backtracking: 0 empty cells (empty_cells = [])
        smallest_grid = copy.deepcopy(solved_grid)
        self.assertTrue(solve_sudoku_backtracking(smallest_grid))
        self.assertEqual(smallest_grid, solved_grid)

        # Ordinary input: single missing cell at (8, 8) -> uniquely 9 via 3x3 box (6..8, 6..8)
        one_blank = copy.deepcopy(solved_grid)
        one_blank[8][8] = 0
        self.assertFalse(is_valid(one_blank, 8, 8, 2))  # 2 already in 3x3 box at (6,6)
        self.assertTrue(is_valid(one_blank, 8, 8, 9))
        self.assertTrue(solve_sudoku_backtracking(one_blank))
        self.assertEqual(one_blank, solved_grid)

        # Re-running print_header after board mutations produces identical header output
        after_solve = io.StringIO()
        print_header(stream=after_solve)
        self.assertEqual(after_solve.getvalue(), EXPECTED_HEADER_OUTPUT)

    def test_iterative_sudoku_solver(self):
        # Sample 9x9 Sudoku puzzle
        grid = [
            [5, 3, 0, 0, 7, 0, 0, 0, 0],
            [6, 0, 0, 1, 9, 5, 0, 0, 0],
            [0, 9, 8, 0, 0, 0, 0, 6, 0],
            [8, 0, 0, 0, 6, 0, 0, 0, 3],
            [4, 0, 0, 8, 0, 3, 0, 0, 1],
            [7, 0, 0, 0, 2, 0, 0, 0, 6],
            [0, 6, 0, 0, 0, 0, 2, 8, 0],
            [0, 0, 0, 4, 1, 9, 0, 0, 5],
            [0, 0, 0, 0, 8, 0, 0, 7, 9]
        ]

        success = solve_sudoku_backtracking(grid)
        self.assertTrue(success)

        # Verify no 0s remain
        for r in range(9):
            for c in range(9):
                val = grid[r][c]
                self.assertNotEqual(val, 0)
                self.assertTrue(is_valid(grid, r, c, val))

if __name__ == "__main__":
    unittest.main()
