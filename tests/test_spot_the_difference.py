"""Tests for games/Spot-the-Difference/Spot-the-Difference.py print_puzzle.

Preconditions verified from source:
- Source line 3 establishes puzzle list: PUZZLES = [
- Source line 52 establishes row zip iteration: for row_number, (left, right) in enumerate(zip(puzzle["left"], puzzle["right"]), start=1):
"""

import importlib.util
import io
import os
import sys
import unittest
from contextlib import redirect_stdout

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGET_FILE = os.path.join(BASE_DIR, "games", "Spot-the-Difference", "Spot-the-Difference.py")

spec = importlib.util.spec_from_file_location("spot_diff", TARGET_FILE)
sd_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd_mod)


class TestSpotTheDifferencePreconditions(unittest.TestCase):
    def test_preconditions_and_data_anchors(self):
        """Verify source line anchors: line 3 PUZZLES list, line 52 row zip iteration."""
        with open(TARGET_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        found_puzzles = any("PUZZLES = [" in line for line in lines)
        found_zip_iter = any('enumerate(zip(puzzle["left"], puzzle["right"])' in line for line in lines)
        
        self.assertTrue(found_puzzles, "Source fixture anchor 'PUZZLES = [' not found")
        self.assertTrue(found_zip_iter, "Source fixture anchor row iteration not found")


class TestPrintPuzzle(unittest.TestCase):
    def test_smallest_valid_input(self):
        """Smallest valid input: 1x1 board {"left": ["A"], "right": ["B"]}."""
        puzzle = {"left": ["A"], "right": ["B"]}
        buf = io.StringIO()
        with redirect_stdout(buf):
            sd_mod.print_puzzle(puzzle)
        output = buf.getvalue()
        
        expected_output = (
            "\nFind the one changed character in the right image.\n"
            "Enter the row and column number, starting from 1.\n\n"
            "Left image           Right image\n"
            "-----------------------------------\n"
            "1. A      B\n"
            "   1\n"
        )
        self.assertEqual(output, expected_output)

    def test_ordinary_input_first_puzzle(self):
        """Ordinary input: PUZZLES[0] (3x9 board)."""
        puzzle = sd_mod.PUZZLES[0]
        buf = io.StringIO()
        with redirect_stdout(buf):
            sd_mod.print_puzzle(puzzle)
        output = buf.getvalue()
        
        # Verify header, formatted rows, and digit ruler footer
        lines = output.splitlines()
        self.assertIn("Left image           Right image", lines)
        self.assertIn("-----------------------------------", lines)
        self.assertIn(r"1.   /\_/\          /\_/\  ", lines)
        self.assertIn("2.  ( o.o )        ( o.O ) ", lines)
        self.assertIn("3.   > ^ <          > ^ <  ", lines)
        self.assertEqual(lines[-1], "   123456789")


if __name__ == "__main__":
    unittest.main()
