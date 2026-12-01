import contextlib
import importlib.util
import io
from pathlib import Path
import random
import sys
import unittest
from unittest import mock


PROJECT = Path(__file__).resolve().parents[2]
MODULE_PATH = Path(__file__).with_name("Text-to-Morse.py")


def load_module():
    original_path = list(sys.path)
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            spec = importlib.util.spec_from_file_location("text_to_morse_under_test", MODULE_PATH)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
    finally:
        sys.path[:] = original_path
    return module


text_to_morse = load_module()


class SleepTimingInvariantTests(unittest.TestCase):
    def assert_conversion(self, function, milliseconds, expected_seconds):
        with mock.patch.object(text_to_morse.time, "sleep") as sleep:
            function(milliseconds)
        sleep.assert_called_once_with(expected_seconds)

    def test_literal_smallest_and_ordinary_inputs(self):
        # Source anchors: Text-to-Morse.py:37 declares ms: int; line 43 converts
        # it to seconds. Zero is the smallest valid duration; 125 ms is ordinary.
        fixtures = ((0, 0.0), (125, 0.125))
        for milliseconds, expected_seconds in fixtures:
            with self.subTest(milliseconds=milliseconds):
                self.assert_conversion(text_to_morse._sleep_ms, milliseconds, expected_seconds)

    def test_fixed_seed_bounded_property_cases(self):
        randomizer = random.Random(54)
        durations = [randomizer.randint(0, 60_000) for _ in range(100)]
        for milliseconds in durations:
            with self.subTest(milliseconds=milliseconds):
                self.assert_conversion(
                    text_to_morse._sleep_ms,
                    milliseconds,
                    milliseconds / 1000.0,
                )

    def test_deliberate_wrong_scale_mutant_is_rejected(self):
        def wrong_scale_mutant(milliseconds):
            text_to_morse.time.sleep(milliseconds / 100.0)

        with self.assertRaises(AssertionError):
            self.assert_conversion(wrong_scale_mutant, 125, 0.125)


if __name__ == "__main__":
    unittest.main()
