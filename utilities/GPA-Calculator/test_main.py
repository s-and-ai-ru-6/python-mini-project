import math
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import main as gpa_main  # noqa: E402


# Independently calculated reference table:
# (courses, grade_points, expected_gpa)
INDEPENDENT_GPA_TABLE = [
    # Prompt core example: A=4 for 3 credits and B=3 for 1 credit -> (4*3 + 3*1) / (3+1) = 15/4 = 3.75
    ([("A", 3), ("B", 1)], {"A": 4.0, "B": 3.0}, 3.75),
    # Single course boundary: B=3 for 2 credits -> 6/2 = 3.0
    ([("B", 2)], {"A": 4.0, "B": 3.0}, 3.0),
    # Mixed courses including zero-credit lab: (4*4 + 3*2 + 0*0) / 6 = 22/6 = 3.6666666666666665
    ([("A", 4), ("B", 2), ("F", 0)], {"A": 4.0, "B": 3.0, "F": 0.0}, 22.0 / 6.0),
    # Custom scale: H=5 for 2 credits, P=2 for 3 credits -> (5*2 + 2*3) / 5 = 16/5 = 3.2
    ([("H", 2), ("P", 3)], {"H": 5.0, "P": 2.0}, 3.2),
]


class TestGPACalculator(unittest.TestCase):
    def test_prompt_example_a3_b1_is_3_75(self):
        grade_points = {"A": 4.0, "B": 3.0}
        courses = [("A", 3), ("B", 1)]
        result = gpa_main.calculate_weighted_gpa(courses, grade_points=grade_points)
        self.assertEqual(result, 3.75)

    def test_compare_against_second_method_and_independent_table(self):
        for courses, grade_points, expected in INDEPENDENT_GPA_TABLE:
            with self.subTest(courses=courses, grade_points=grade_points):
                primary = gpa_main.calculate_weighted_gpa(courses, grade_points=grade_points)
                secondary = gpa_main.calculate_gpa_normalized_weights(courses, grade_points=grade_points)
                self.assertTrue(
                    math.isclose(primary, expected, rel_tol=1e-12, abs_tol=1e-12),
                    f"primary={primary} != expected={expected}",
                )
                self.assertTrue(
                    math.isclose(primary, secondary, rel_tol=1e-12, abs_tol=1e-12),
                    f"primary={primary} != secondary={secondary}",
                )

    def test_zero_total_credits_rejected(self):
        grade_points = {"A": 4.0, "B": 3.0}
        with self.assertRaises(ValueError):
            gpa_main.calculate_weighted_gpa([("A", 0), ("B", 0)], grade_points=grade_points)
        with self.assertRaises(ValueError):
            gpa_main.calculate_weighted_gpa([], grade_points=grade_points)

    def test_unknown_grade_rejected(self):
        grade_points = {"A": 4.0, "B": 3.0}
        with self.assertRaises(ValueError):
            gpa_main.calculate_weighted_gpa([("A", 3), ("Z", 1)], grade_points=grade_points)

    def test_negative_credits_rejected(self):
        grade_points = {"A": 4.0, "B": 3.0}
        with self.assertRaises(ValueError):
            gpa_main.calculate_weighted_gpa([("A", -1)], grade_points=grade_points)

    def test_import_has_no_side_effects_and_cli_runs_under_main_guard(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(MODULE_DIR / "main.py"),
                "--scale",
                "A=4,B=3",
                "--course",
                "A:3",
                "--course",
                "B:1",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("3.75", proc.stdout)


if __name__ == "__main__":
    unittest.main()
