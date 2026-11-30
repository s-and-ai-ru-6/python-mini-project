"""Tests and executable documentation verification for Pathfinding-Visualizer.py.

Preconditions verified from source lines:
- Source line 14: neighbors = [] in get_neighbors
- Source line 22: rows, cols = len(grid), len(grid[0]) in run_dijkstra
"""

import doctest
import importlib.util
import os
import sys
import unittest
from unittest.mock import patch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGET_FILE = os.path.join(BASE_DIR, "utilities", "Pathfinding-Visualizer", "Pathfinding-Visualizer.py")

spec = importlib.util.spec_from_file_location("pathfinding_visualizer", TARGET_FILE)
pv_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pv_mod)


class TestPathfindingVisualizerPreconditions(unittest.TestCase):
    def test_preconditions_and_data_anchors(self):
        """Verify source line anchors: line 14 neighbors = [], line 22 rows, cols."""
        with open(TARGET_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # Verify line anchors exist in source
        found_neighbors_anchor = any("neighbors = []" in line for line in lines)
        found_grid_shape_anchor = any("rows, cols = len(grid), len(grid[0])" in line for line in lines)
        
        self.assertTrue(found_neighbors_anchor, "Source fixture anchor 'neighbors = []' not found")
        self.assertTrue(found_grid_shape_anchor, "Source fixture anchor 'rows, cols = len(grid), len(grid[0])' not found")


class TestClearScreen(unittest.TestCase):
    def test_smallest_valid_input_default_env(self):
        """Smallest valid input: clear_screen() with 0 arguments in ambient environment."""
        with patch.object(pv_mod.os, "system") as mock_system:
            mock_system.return_value = 0
            result = pv_mod.clear_screen()
            
            # Decisive state transition: dispatches OS-specific command
            expected_cmd = "cls" if os.name == "nt" else "clear"
            mock_system.assert_called_once_with(expected_cmd)
            self.assertIsNone(result)

    def test_ordinary_input_posix_environment(self):
        """Ordinary input: clear_screen() under POSIX OS configuration."""
        with patch.object(pv_mod.os, "name", "posix"):
            with patch.object(pv_mod.os, "system") as mock_system:
                mock_system.return_value = 0
                result = pv_mod.clear_screen()
                mock_system.assert_called_once_with("clear")
                self.assertIsNone(result)

    def test_ordinary_input_windows_environment(self):
        """Ordinary input: clear_screen() under Windows NT OS configuration."""
        with patch.object(pv_mod.os, "name", "nt"):
            with patch.object(pv_mod.os, "system") as mock_system:
                mock_system.return_value = 0
                result = pv_mod.clear_screen()
                mock_system.assert_called_once_with("cls")
                self.assertIsNone(result)

    def test_docstring_worked_example_execution(self):
        """Execute and assert the documentation example in clear_screen docstring."""
        finder = doctest.DocTestFinder()
        runner = doctest.DocTestRunner(verbose=False)
        tests = finder.find(pv_mod.clear_screen, name="clear_screen", globs=pv_mod.__dict__)
        self.assertGreater(len(tests), 0, "No doctests found in clear_screen")
        for test in tests:
            runner.run(test)
        self.assertEqual(runner.failures, 0, f"Docstring example failed: {runner.failures} failures")


if __name__ == "__main__":
    unittest.main()
