
import os
import sys
import unittest
import importlib.util

from pathlib import Path
from collections import Counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SOURCE = Path(os.environ.get(
    "QUICK_SORT_SOURCE",
    str(ROOT / "math/Quick-Sort/Quick-Sort.py")
))

spec = importlib.util.spec_from_file_location(
    "quick_sort_module", SOURCE
)

module = importlib.util.module_from_spec(spec)

with patch(
    "builtins.input",
    side_effect=AssertionError("Unexpected CLI input")
):
    spec.loader.exec_module(module)

quick_sort = module.quick_sort


class TestQuickSort(unittest.TestCase):

    def check_sort(self, values, expected, reverse=False):

        original = values.copy()

        actual = quick_sort(values, reverse)

        print(
            f"\nInput: {original}\n"
            f"Reverse: {reverse}\n"
            f"Expected: {expected}\n"
            f"Actual: {actual}",
            flush=True
        )

        self.assertIsInstance(actual, list)
        self.assertEqual(actual, expected)

        # Check that duplicates are preserved.
        self.assertEqual(
            Counter(actual),
            Counter(original)
        )

        # The input must not be modified.
        self.assertEqual(values, original)

        # The output must be a new list.
        self.assertIsNot(actual, values)

    def test_unsorted(self):
        self.check_sort(
            [3, 1, 2],
            [1, 2, 3]
        )

    def test_duplicates(self):
        self.check_sort(
            [2, 2, 1],
            [1, 2, 2]
        )

    def test_already_sorted(self):
        self.check_sort(
            [1, 2, 3],
            [1, 2, 3]
        )

    def test_reverse_sorted(self):
        self.check_sort(
            [3, 2, 1],
            [1, 2, 3]
        )

    def test_empty(self):
        self.check_sort([], [])

    def test_single(self):
        self.check_sort([5], [5])

    def test_descending(self):
        self.check_sort(
            [3, 1, 2],
            [3, 2, 1],
            reverse=True
        )

    def test_negative_numbers(self):
        self.check_sort(
            [-1, -5, 0],
            [-5, -1, 0]
        )

    def test_all_equal(self):
        self.check_sort(
            [2, 2, 2],
            [2, 2, 2]
        )

    def test_minimal_pivot_preserved(self):
        self.check_sort(
            [2, 1],
            [1, 2]
        )

    def test_default_order(self):
        self.assertEqual(
            quick_sort([3, 1, 2]),
            [1, 2, 3]
        )


if __name__ == "__main__":
    unittest.main()
