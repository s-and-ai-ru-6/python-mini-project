import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

path = ROOT / "math/Quadratic-Solver/Quadratic-Solver.py"

spec = importlib.util.spec_from_file_location(
    "quadratic", path
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TestQuadratic(unittest.TestCase):

    def test_known_roots(self):
        count = 0

        for p in range(-2, 3):
            for q in range(-2, 3):
                a = 1
                b = -(p + q)
                c = p * q

                expected = sorted([p, q])
                expected_d = (p - q) ** 2

                expected_type = (
                    "repeated_real" if p == q
                    else "distinct_real"
                )

                with self.subTest(p=p, q=q):
                    kind, r1, r2, d = (
                        module.solve_quadratic(a, b, c)
                    )

                    self.assertEqual(kind, expected_type)
                    self.assertEqual(
                        sorted([r1, r2]), expected
                    )
                    self.assertEqual(d, expected_d)

                    count += 1

        self.assertEqual(count, 25)

    def test_zero_roots(self):
        self.assertEqual(
            module.solve_quadratic(1, 0, 0),
            ("repeated_real", 0, 0, 0)
        )

    def test_ordinary_case(self):
        self.assertEqual(
            module.solve_quadratic(1, -5, 6),
            ("distinct_real", 3, 2, 1)
        )

    def test_complex_roots(self):
        kind, r1, r2, d = (
            module.solve_quadratic(1, 0, 1)
        )

        self.assertEqual(kind, "complex")
        self.assertEqual({r1, r2}, {1j, -1j})
        self.assertEqual(d, -4)

    def test_zero_coefficient(self):
        with self.assertRaises(ValueError):
            module.solve_quadratic(0, 2, 1)


if __name__ == "__main__":
    unittest.main()