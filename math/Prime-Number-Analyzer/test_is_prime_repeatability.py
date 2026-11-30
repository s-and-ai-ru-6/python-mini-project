"""Repeatability / isolation checks for is_prime in Prime-Number-Analyzer.py.

Findings (SRC = math/Prime-Number-Analyzer/Prime-Number-Analyzer.py):
  * is_prime (line 12) is a pure function of one int: it reads only `num` and
    math.sqrt (lines 14-23). No clock, randomness, network, file or GUI use, and
    no module state is written, so no code seam is needed.
  * Importing the module has side effects (sys.path.append, lines 5-9, and the
    utils.validation import, line 10); main() only runs under __main__ (line 210).
    load_fresh() therefore loads a new module object each time, blocks input(),
    and restores sys.path.
Invariant: is_prime(n) is True iff n is prime, with the same answer on repeated
calls, in fresh module state, and after other valid inputs.
"""
import builtins
import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

SRC = pathlib.Path(__file__).resolve().parent / "Prime-Number-Analyzer.py"

# Literal fixture: smallest non-prime edge (1), the even prime (2), an odd composite (9), an odd prime (11)
FIXTURE = {1: False, 2: True, 9: False, 11: True}
SIEVE_THROUGH_12 = [2, 3, 5, 7, 11]


def load_fresh():
    """Load a brand-new module object; fail if input() is called at import."""
    saved_path = list(sys.path)
    spec = importlib.util.spec_from_file_location("prime_analyzer_fresh", SRC)
    mod = importlib.util.module_from_spec(spec)
    try:
        with mock.patch.object(builtins, "input",
                               side_effect=AssertionError("input() called at import")):
            spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved_path
    return mod


def naive_is_prime(n):
    """Independent definition: n > 1 and no divisor in 2..n-1."""
    return n > 1 and all(n % d for d in range(2, n))


class IsPrimeRepeatability(unittest.TestCase):
    def test_fixture_literals(self):
        # SRC:14-15 (num < 2 -> False), 16-17 (2 -> True), 18-19 (even -> False),
        #     20-23 (9: range(3,4,2) -> 9 % 3 == 0 -> False; 11: no divisor -> True)
        mod = load_fresh()
        for n, expected in FIXTURE.items():
            self.assertIs(mod.is_prime(n), expected, f"is_prime({n})")

    def test_same_fixture_twice_in_fresh_state(self):
        first = {n: load_fresh().is_prime(n) for n in FIXTURE}
        second = {n: load_fresh().is_prime(n) for n in FIXTURE}
        self.assertEqual(first, FIXTURE)
        self.assertEqual(second, FIXTURE)

    def test_unaffected_by_other_valid_input(self):
        mod = load_fresh()
        for other in (0, 97, 100, 7919, 2, 1, -7):
            mod.is_prime(other)
            self.assertEqual({n: mod.is_prime(n) for n in FIXTURE}, FIXTURE,
                             f"after is_prime({other})")

    def test_module_state_not_modified_by_calls(self):
        # SRC:12-23 writes no globals
        mod = load_fresh()
        before = dict(vars(mod))
        for n in list(FIXTURE) + [97, 100]:
            mod.is_prime(n)
        after = vars(mod)
        self.assertEqual(set(before), set(after))
        for key, value in before.items():
            self.assertIs(after[key], value, key)

    def test_sieve_through_12_agrees_with_is_prime(self):
        # SRC:25-35: generate_primes_up_to(limit) is inclusive (sieve has limit + 1 slots)
        mod = load_fresh()
        primes = mod.generate_primes_up_to(12)
        self.assertEqual(primes, SIEVE_THROUGH_12)
        self.assertEqual([n for n in range(13) if mod.is_prime(n)], SIEVE_THROUGH_12)
        self.assertIn(11, mod.generate_primes_up_to(11))  # upper bound itself is included

    def test_matches_naive_definition(self):
        mod = load_fresh()
        for n in range(-5, 300):
            self.assertEqual(mod.is_prime(n), naive_is_prime(n), f"n={n}")

    def test_import_does_not_run_main_or_read_input(self):
        # load_fresh() raises if input() is called; main() must not have run at import
        mod = load_fresh()
        self.assertTrue(callable(mod.main))


if __name__ == "__main__":
    unittest.main()
