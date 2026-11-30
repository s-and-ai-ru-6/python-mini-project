"""Regression tests for _build_namespace in Scientific-Graphing-Calculator.py.

SRC line numbers refer to the file at upstream commit 2a5b4c4 (before refactoring).
Contract of _build_namespace(x_val=None):
  * returns a new dict every call and does not modify x_val or module state,
  * always contains the public names of math (line 25) plus abs and round (26-27),
  * only when x_val is not None (line 28): adds x (29), every numpy ufunc (33-35),
    and numpy's pi and e (36-37); non-ufunc numpy names are never exposed.
"""
import builtins
import importlib.util
import math
import os
import pathlib
import random
import unittest
from unittest import mock

os.environ.setdefault("MPLBACKEND", "Agg")  # the module imports matplotlib.pyplot
import numpy as np

SRC = pathlib.Path(__file__).resolve().parent / "Scientific-Graphing-Calculator.py"

MATH_NAMES = {n for n in dir(math) if not n.startswith("_")}
NUMPY_UFUNCS = {k for k, v in vars(np).items() if isinstance(v, np.ufunc)}


def load_fresh():
    """Load a new module object; fail if input() is called at import."""
    spec = importlib.util.spec_from_file_location("sgc_fresh", SRC)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch.object(builtins, "input",
                           side_effect=AssertionError("input() called at import")):
        spec.loader.exec_module(mod)
    return mod


class BuildNamespace(unittest.TestCase):
    def setUp(self):
        self.mod = load_fresh()

    def test_smallest_input_no_x(self):
        # SRC:25 math names, :26-27 abs/round, :28 x only when x_val is not None, :38 return
        names = self.mod._build_namespace()
        self.assertIsInstance(names, dict)
        self.assertEqual(set(names), MATH_NAMES | {"abs", "round"})
        self.assertNotIn("x", names)
        self.assertIs(names["abs"], abs)
        self.assertIs(names["round"], round)
        self.assertIs(names["sin"], math.sin)
        self.assertIs(names["sqrt"], math.sqrt)
        self.assertEqual(names["pi"], 3.141592653589793)
        self.assertEqual(names["e"], 2.718281828459045)

    def test_ordinary_input_with_x(self):
        # SRC:28-29 x, :33-35 numpy ufuncs, :36-37 numpy pi/e, :25 math-only names kept
        names = self.mod._build_namespace(2.0)
        self.assertEqual(names["x"], 2.0)
        self.assertIs(names["sin"], np.sin)
        self.assertIs(names["sqrt"], np.sqrt)
        np.testing.assert_allclose(names["sqrt"](np.array([4.0, 9.0])), [2.0, 3.0])
        self.assertEqual(names["pi"], 3.141592653589793)
        self.assertEqual(names["e"], 2.718281828459045)
        self.assertIs(names["factorial"], math.factorial)  # math-only, not a ufunc
        self.assertIs(names["isqrt"], math.isqrt)
        self.assertEqual(names["abs"](-3), 3)              # numpy may replace builtin abs
        self.assertIs(names["round"], round)
        self.assertEqual(set(names), MATH_NAMES | {"abs", "round", "x"} | NUMPY_UFUNCS)

    def test_only_ufuncs_leak_from_numpy(self):
        # SRC:33-35: non-ufunc numpy names must not be exposed
        names = self.mod._build_namespace(1.0)
        for leaked in ("array", "zeros", "save", "load", "linspace", "mean"):
            self.assertNotIn(leaked, names)
        extra = set(names) - MATH_NAMES - {"abs", "round", "x"}
        for key in extra:
            self.assertIsInstance(names[key], np.ufunc, key)

    def test_x_zero_still_defined(self):
        # SRC:28 uses `is not None`, not truthiness
        names = self.mod._build_namespace(0)
        self.assertIn("x", names)
        self.assertEqual(names["x"], 0)
        self.assertIs(names["sin"], np.sin)

    def test_array_x_same_object_and_unmodified(self):
        arr = np.array([0.0, 1.0, 2.0])
        names = self.mod._build_namespace(arr)
        self.assertIs(names["x"], arr)
        np.testing.assert_array_equal(arr, [0.0, 1.0, 2.0])

    def test_fresh_dict_each_call_and_no_shared_state(self):
        before = dict(vars(self.mod))
        n1 = self.mod._build_namespace(1.0)
        n1["pi"] = 0
        n1["x"] = 99
        n2 = self.mod._build_namespace(1.0)
        self.assertIsNot(n1, n2)
        self.assertEqual(n2["pi"], 3.141592653589793)
        self.assertEqual(n2["x"], 1.0)
        self.assertEqual(math.pi, 3.141592653589793)
        self.assertEqual(np.pi, 3.141592653589793)
        after = vars(self.mod)
        self.assertEqual(set(before), set(after))
        for key, value in before.items():
            self.assertIs(after[key], value, key)

    def test_public_behaviour_through_evaluate_expression(self):
        ev = self.mod.evaluate_expression
        self.assertEqual(ev("2*pi"), 6.283185307179586)
        self.assertEqual(ev("sqrt(16)"), 4.0)
        self.assertEqual(ev("x**2 + 1", 3), 10)
        self.assertEqual(ev("sin(x)", 0.0), 0.0)
        np.testing.assert_array_equal(ev("2*x", np.array([1.0, 2.0])), [2.0, 4.0])
        with self.assertRaisesRegex(ValueError, "unknown name 'x'"):
            ev("x + 1")
        with self.assertRaisesRegex(ValueError, "unknown function 'save'"):
            ev("save(x)", 1.0)

    def test_100_seeded_cases(self):
        rng = random.Random(20260102)
        full = MATH_NAMES | {"abs", "round", "x"} | NUMPY_UFUNCS
        base = MATH_NAMES | {"abs", "round"}
        for i in range(100):
            x = None if rng.random() < 0.2 else rng.uniform(-100, 100)
            names = self.mod._build_namespace(x)
            if x is None:
                self.assertEqual(set(names), base, f"case {i}")
                self.assertNotIn("x", names, f"case {i}")
            else:
                self.assertEqual(set(names), full, f"case {i}")
                self.assertIs(names["x"], x, f"case {i}")
            self.assertEqual(names["pi"], 3.141592653589793, f"case {i}")
            self.assertEqual(names["e"], 2.718281828459045, f"case {i}")


if __name__ == "__main__":
    unittest.main()
