
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().with_name("main.py")

spec = importlib.util.spec_from_file_location(
    "word_counter", SOURCE
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

count_words = module.count_words


class TestWordCounter(unittest.TestCase):

    def check_result(self, text, expected):
        actual = count_words(text)

        print(
            f"\nInput: {text!r}\n"
            f"Expected: {expected}\n"
            f"Actual: {actual}"
        )

        self.assertEqual(actual, expected)

    def test_required_example(self):
        self.check_result(
            "Tea, tea! coffee",
            {"tea": 2, "coffee": 1}
        )

    def test_empty_input(self):
        self.check_result("", {})

    def test_case_insensitive(self):
        self.check_result(
            "HELLO Hello hello",
            {"hello": 3}
        )

    def test_punctuation(self):
        self.check_result(
            "apple, apple! banana.",
            {"apple": 2, "banana": 1}
        )

    def test_whitespace(self):
        self.check_result(
            "tea\tcoffee\ntea",
            {"tea": 2, "coffee": 1}
        )

    def test_only_punctuation(self):
        self.check_result("!!! ... ???", {})

    def test_single_word(self):
        self.check_result(
            "Python",
            {"python": 1}
        )

    def test_internal_punctuation(self):
        self.check_result(
            "don't don't",
            {"don't": 2}
        )

    def test_only_whitespace(self):
        self.check_result(" \t\n ", {})

    def test_import_without_cli(self):
        result = subprocess.run(
            [sys.executable, "-c", "import main"],
            cwd=SOURCE.parent,
            input="",
            capture_output=True,
            text=True,
            timeout=5
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
