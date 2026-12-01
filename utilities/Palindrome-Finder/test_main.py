import contextlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest import mock


MODULE_PATH = Path(__file__).with_name("main.py")
PROJECT_ROOT = MODULE_PATH.parents[2]
SPEC = importlib.util.spec_from_file_location("palindrome_finder", MODULE_PATH)
palindrome_finder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(palindrome_finder)


class PalindromeFinderTests(unittest.TestCase):
    def assert_contract(self, candidate):
        self.assertEqual(candidate(["Level", "cat", "radar"]), ["Level", "radar"])
        self.assertEqual(candidate([""]), [""])

    def test_literal_examples_preserve_source_words_and_order(self):
        self.assertEqual(
            palindrome_finder.find_palindromes(["Level", "cat", "radar"]),
            ["Level", "radar"],
        )

    def test_empty_word_is_a_palindrome(self):
        self.assertEqual(palindrome_finder.find_palindromes([""]), [""])

    def test_import_does_not_prompt_or_print(self):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=AssertionError("prompted")):
            with contextlib.redirect_stdout(output):
                spec = importlib.util.spec_from_file_location("palindrome_import_check", MODULE_PATH)
                imported = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(imported)
        self.assertEqual(output.getvalue(), "")

    def test_mutant_without_lowercase_normalization_is_rejected(self):
        def case_sensitive_mutant(words):
            return [word for word in words if word == word[::-1]]

        with self.assertRaises(AssertionError):
            self.assert_contract(case_sensitive_mutant)

    def test_cli_prints_expected_order(self):
        output = io.StringIO()
        with mock.patch("builtins.input", return_value="Level cat radar"):
            with contextlib.redirect_stdout(output):
                palindrome_finder.main()
        self.assertIn("Level, radar", output.getvalue())

    def test_project_is_registered_at_its_importable_path(self):
        registry = json.loads((PROJECT_ROOT / "projects_registry.json").read_text())
        entry = next(project for project in registry if project["name"] == "Palindrome Finder")
        self.assertEqual(entry["path"], "utilities/Palindrome-Finder/main.py")
        self.assertTrue((PROJECT_ROOT / entry["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
