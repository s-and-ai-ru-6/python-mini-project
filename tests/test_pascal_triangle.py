"""Tests for math/Pascal-Triangle/Pascal-Triangle.py generate_pascal_triangle.

Preconditions verified from source:
- Source line 14 establishes triangle accumulator anchor: triangle = []
- Source line 17 establishes row initialization anchor: row = [1]
- Source line 12-13 establishes absent-result boundary: if n <= 0: return []
"""

import importlib.util
import math
import os
import sys
import unittest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGET_FILE = os.path.join(BASE_DIR, "math", "Pascal-Triangle", "Pascal-Triangle.py")

spec = importlib.util.spec_from_file_location("pascal_triangle", TARGET_FILE)
pt_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt_mod)


def independent_pascal_triangle(n: int) -> list[list[int]]:
    """Independently calculate Pascal's triangle rows using binomial coefficients."""
    if n <= 0:
        return []
    res = []
    for r in range(n):
        res.append([math.comb(r, k) for k in range(r + 1)])
    return res


class TestPascalTrianglePreconditions(unittest.TestCase):
    def test_preconditions_and_data_anchors(self):
        """Verify source line anchors: line 14 triangle = [], line 17 row = [1]."""
        with open(TARGET_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        found_triangle_anchor = any("triangle = []" in line for line in lines)
        found_row_anchor = any("row = [1]" in line for line in lines)
        
        self.assertTrue(found_triangle_anchor, "Source fixture anchor 'triangle = []' not found")
        self.assertTrue(found_row_anchor, "Source fixture anchor 'row = [1]' not found")


class TestGeneratePascalTriangle(unittest.TestCase):
    def test_absent_result_smallest_valid_input_zero(self):
        """Smallest non-positive valid input: n=0 returns empty list []."""
        result = pt_mod.generate_pascal_triangle(0)
        self.assertEqual(result, [])
        self.assertEqual(result, independent_pascal_triangle(0))

    def test_absent_result_negative_inputs(self):
        """Negative inputs exercise absent-result branch returning []."""
        self.assertEqual(pt_mod.generate_pascal_triangle(-1), [])
        self.assertEqual(pt_mod.generate_pascal_triangle(-5), [])
        self.assertEqual(pt_mod.generate_pascal_triangle(-1), independent_pascal_triangle(-1))

    def test_smallest_positive_input(self):
        """Smallest positive input: n=1 returns single-row triangle [[1]]."""
        result = pt_mod.generate_pascal_triangle(1)
        expected = [[1]]
        self.assertEqual(result, expected)
        self.assertEqual(result, independent_pascal_triangle(1))

    def test_ordinary_input(self):
        """Ordinary input: n=5 returns 5 rows with literal expected outputs."""
        result = pt_mod.generate_pascal_triangle(5)
        expected = [
            [1],
            [1, 1],
            [1, 2, 1],
            [1, 3, 3, 1],
            [1, 4, 6, 4, 1]
        ]
        self.assertEqual(result, expected)
        self.assertEqual(result, independent_pascal_triangle(5))


if __name__ == "__main__":
    unittest.main()
