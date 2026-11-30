"""Failure-path tests for utilities/Roman-Numerals/main.py (R26-T038).

Contract under test:
  * to_roman(n) encodes whole numbers 1..3999 as canonical Roman numerals;
    anything else raises RomanNumeralError (a ValueError) with an actionable message.
  * convert_many(numbers) returns a NEW list and never modifies the caller's data;
    a bad item raises an error naming its index.
  * Importing the module prompts for nothing, writes no files and does not run the CLI.
  * main() is an input loop: bad input prints an error line and the loop continues.
Expected values come from the task brief and from an independent parser plus a
canonical-form regex defined below, not from the implementation.
"""
import builtins
import contextlib
import importlib.util
import io
import os
import pathlib
import re
import tempfile
import unittest
from unittest import mock

SRC = pathlib.Path(__file__).resolve().parent / "main.py"
PROMPT = "🎯 Enter a number (1-3999) or q to quit: "
TITLE = "🔢 Roman Numeral Converter 🔢"
GOODBYE = "👋 Thanks for using Roman Numeral Converter! Goodbye!"
RANGE = "Cannot convert {} to a Roman numeral: use a whole number from 1 to 3999."
TYPE = "Cannot convert {} to a Roman numeral: expected a whole number (int), got {}."
NOT_A_NUMBER = "{} is not a whole number: type digits such as 1994, or q to quit."

CANONICAL = re.compile(r"M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})")
VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def from_roman(s):
    """Independent parser: a smaller symbol before a larger one is subtracted."""
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v, nxt = VALUES[a], VALUES.get(b, 0)
        total += -v if v < nxt else v
    return total


def load_fresh():
    """Load a new module object; fail if input() is called at import."""
    spec = importlib.util.spec_from_file_location("roman_fresh", SRC)
    mod = importlib.util.module_from_spec(spec)
    with mock.patch.object(builtins, "input",
                           side_effect=AssertionError("input() called at import")):
        spec.loader.exec_module(mod)
    return mod


def run_cli(mod, inputs):
    buf = io.StringIO()
    with mock.patch.object(builtins, "input", side_effect=inputs) as fake, \
            contextlib.redirect_stdout(buf):
        ret = mod.main()
    return ret, buf.getvalue().splitlines(), fake


@contextlib.contextmanager
def in_tempdir():
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        try:
            yield pathlib.Path(d)
        finally:
            os.chdir(old)


class RomanCore(unittest.TestCase):
    def setUp(self):
        self.mod = load_fresh()

    def test_literal_examples(self):
        cases = {1: "I", 4: "IV", 9: "IX", 40: "XL", 58: "LVIII", 90: "XC",
                 400: "CD", 900: "CM", 1994: "MCMXCIV", 2024: "MMXXIV",
                 3888: "MMMDCCCLXXXVIII", 3999: "MMMCMXCIX"}
        for n, expected in cases.items():
            with self.subTest(n=n):
                self.assertEqual(self.mod.to_roman(n), expected)

    def test_zero_and_out_of_range_rejected_with_actionable_message(self):
        for n in (0, -1, 4000):
            with self.subTest(n=n):
                with self.assertRaises(self.mod.RomanNumeralError) as cm:
                    self.mod.to_roman(n)
                self.assertIsInstance(cm.exception, ValueError)
                self.assertEqual(str(cm.exception), RANGE.format(n))

    def test_wrong_types_rejected(self):
        for value, type_name in [(3.0, "float"), ("5", "str"), (None, "NoneType"),
                                 (True, "bool"), ([1], "list")]:
            with self.subTest(value=value):
                with self.assertRaises(self.mod.RomanNumeralError) as cm:
                    self.mod.to_roman(value)
                self.assertEqual(str(cm.exception), TYPE.format(repr(value), type_name))

    def test_every_value_is_canonical_and_round_trips(self):
        outputs = []
        for n in range(1, 4000):
            r = self.mod.to_roman(n)
            self.assertTrue(r and CANONICAL.fullmatch(r), f"{n} -> {r!r}")
            self.assertEqual(from_roman(r), n, f"{n} -> {r!r}")
            outputs.append(r)
        self.assertEqual(len(set(outputs)), 3999)

    def test_convert_many_returns_new_list(self):
        nums = [1, 4, 9]
        out = self.mod.convert_many(nums)
        self.assertEqual(out, ["I", "IV", "IX"])
        self.assertIsNot(out, nums)
        self.assertEqual(nums, [1, 4, 9])
        self.assertEqual(self.mod.convert_many((58, 1994)), ["LVIII", "MCMXCIV"])
        self.assertEqual(self.mod.convert_many([]), [])

    def test_failure_leaves_caller_data_intact(self):
        data = [1, 4, 0, 9]
        with self.assertRaises(self.mod.RomanNumeralError) as cm:
            self.mod.convert_many(data)
        self.assertEqual(str(cm.exception), "Item at index 2: " + RANGE.format(0))
        self.assertEqual(data, [1, 4, 0, 9])
        mixed = [1, "x"]
        with self.assertRaises(self.mod.RomanNumeralError) as cm:
            self.mod.convert_many(mixed)
        self.assertEqual(str(cm.exception), "Item at index 1: " + TYPE.format("'x'", "str"))
        self.assertEqual(mixed, [1, "x"])

    def test_failures_leave_module_state_intact(self):
        before = dict(vars(self.mod))
        for bad in (0, 4000, "5", None):
            with self.assertRaises(self.mod.RomanNumeralError):
                self.mod.to_roman(bad)
        after = vars(self.mod)
        self.assertEqual(set(before), set(after))
        for key, value in before.items():
            self.assertIs(after[key], value, key)

    def test_failures_leave_files_intact(self):
        with in_tempdir() as d:
            sample = d / "sample.txt"
            sample.write_bytes(b"keep me\n")
            before = sorted(os.listdir(d))
            for bad in (0, -7, 4000, "5"):
                with self.assertRaises(self.mod.RomanNumeralError):
                    self.mod.to_roman(bad)
            with self.assertRaises(self.mod.RomanNumeralError):
                self.mod.convert_many([1, 0])
            run_cli(self.mod, ["0", "abc", "4000", "q"])
            self.assertEqual(sorted(os.listdir(d)), before)
            self.assertEqual(sample.read_bytes(), b"keep me\n")

    def test_import_has_no_side_effects(self):
        with in_tempdir() as d:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                mod = load_fresh()  # raises if input() is called
            self.assertEqual(buf.getvalue(), "")
            self.assertEqual(os.listdir(d), [])
            self.assertNotEqual(mod.__name__, "__main__")
            self.assertTrue(callable(mod.main))


class RomanCli(unittest.TestCase):
    def setUp(self):
        self.mod = load_fresh()

    def test_session_with_good_and_bad_input(self):
        inputs = ["1994", "0", "abc", "   ", "4000", "+58", "  42  ", "-5", "3.5", "q"]
        ret, lines, fake = run_cli(self.mod, inputs)
        self.assertIsNone(ret)
        self.assertIn(TITLE, lines)
        self.assertIn(GOODBYE, lines)
        self.assertEqual(fake.call_args_list, [mock.call(PROMPT)] * 10)
        results = [ln for ln in lines if ln.startswith(("✅", "❌"))]
        self.assertEqual(results, [
            "✅ 1994 = MCMXCIV",
            "❌ " + RANGE.format(0),
            "❌ " + NOT_A_NUMBER.format("'abc'"),
            "❌ Nothing entered: type a whole number from 1 to 3999, or q to quit.",
            "❌ " + RANGE.format(4000),
            "✅ 58 = LVIII",
            "✅ 42 = XLII",
            "❌ " + RANGE.format(-5),
            "❌ " + NOT_A_NUMBER.format("'3.5'"),
        ])

    def test_huge_digit_string_is_rejected_not_crashed(self):
        _, lines, _ = run_cli(self.mod, ["9" * 5000, "q"])
        self.assertIn("❌ That number is too large: use a whole number from 1 to 3999.", lines)
        self.assertIn(GOODBYE, lines)

    def test_uppercase_q_quits(self):
        ret, lines, fake = run_cli(self.mod, ["Q"])
        self.assertIsNone(ret)
        self.assertIn(GOODBYE, lines)
        self.assertEqual(fake.call_count, 1)

    def test_end_of_input_exits_cleanly(self):
        ret, lines, _ = run_cli(self.mod, [EOFError()])
        self.assertIsNone(ret)
        self.assertIn(GOODBYE, lines)


if __name__ == "__main__":
    unittest.main()
