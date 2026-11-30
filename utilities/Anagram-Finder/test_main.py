"""Unit and failure-path tests for utilities/Anagram-Finder/main.py."""

import copy
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parent / "main.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("anagram_finder_main", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["anagram_finder_main"] = module
    spec.loader.exec_module(module)
    return module


class TestAnagramFinder(unittest.TestCase):
    def test_import_has_no_side_effects(self):
        # Importing must not prompt (input), write files, or print CLI banners.
        buf = io.StringIO()
        with (
            patch("builtins.input", side_effect=AssertionError("input() called on import")),
            patch("sys.stdout", buf),
        ):
            mod = _load_module()
        self.assertEqual(buf.getvalue(), "")
        self.assertTrue(callable(mod.find_anagrams))

    def test_contract_listen_and_repeated_letters(self):
        mod = _load_module()
        # Core example from specification
        words = ["silent", "enlist", "listen", "banana"]
        snapshot = copy.deepcopy(words)
        result = mod.find_anagrams("listen", words)
        self.assertEqual(result, ["silent", "enlist"])
        self.assertEqual(words, snapshot)

        # Case-insensitive query exclusion & repeated-letter multiplicity matters
        self.assertEqual(
            mod.find_anagrams("aabb", ["baba", "abba", "abbb", "aaab", "AABB"]),
            ["baba", "abba"],
        )

    def test_smallest_valid_input(self):
        mod = _load_module()
        self.assertEqual(mod.find_anagrams("a", ["a"]), [])
        self.assertEqual(mod.find_anagrams("a", ["a", "b"]), [])

    def test_failure_paths_actionable_and_leave_caller_data_intact(self):
        mod = _load_module()

        # 1. Invalid query leaves caller dictionary list untouched
        caller_words = ["silent", "enlist"]
        before = list(caller_words)
        with self.assertRaises(mod.AnagramFinderError) as ctx:
            mod.find_anagrams("", caller_words)
        self.assertIn("empty", str(ctx.exception).lower())
        self.assertEqual(caller_words, before)

        # 2. Invalid dictionary entry (non-alpha) rejects cleanly and preserves caller list
        bad_words = ["silent", "123", "enlist"]
        bad_snapshot = list(bad_words)
        with self.assertRaises(mod.AnagramFinderError) as ctx_bad:
            mod.find_anagrams("listen", bad_words)
        self.assertIn("dictionary[1]", str(ctx_bad.exception))
        self.assertIn("alphabetic", str(ctx_bad.exception).lower())
        self.assertEqual(bad_words, bad_snapshot)

        # 3. Bare string passed as dictionary fails with actionable TypeError
        with self.assertRaises(TypeError) as ctx_type:
            mod.find_anagrams("listen", "silent")
        self.assertIn("iterable of word strings", str(ctx_type.exception))

    def test_failure_leaves_existing_files_intact(self):
        mod = _load_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            dict_file = tmp / "words.txt"
            dict_file.write_text("silent\nenlist\n123bad\n", encoding="utf-8")
            dict_bytes_before = dict_file.read_bytes()

            out_file = tmp / "existing_output.txt"
            sentinel = "KEEP_THIS_CONTENT_UNTOUCHED\n"
            out_file.write_text(sentinel, encoding="utf-8")

            # Dictionary contains invalid token '123bad' -> must fail AND keep out_file intact
            with self.assertRaises(mod.AnagramFinderError):
                mod.find_anagrams_from_file("listen", dict_file, output_path=out_file)

            self.assertEqual(out_file.read_text(encoding="utf-8"), sentinel)
            self.assertEqual(dict_file.read_bytes(), dict_bytes_before)

            # Missing dictionary file -> FileNotFoundError and out_file remains intact
            with self.assertRaises(FileNotFoundError) as ctx_missing:
                mod.find_anagrams_from_file("listen", tmp / "missing.txt", output_path=out_file)
            self.assertIn("Dictionary file not found", str(ctx_missing.exception))
            self.assertEqual(out_file.read_text(encoding="utf-8"), sentinel)

    def test_cli_exit_codes_and_output(self):
        mod = _load_module()
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with patch("sys.stdout", stdout_buf), patch("sys.stderr", stderr_buf):
            code = mod.main(["--query", "listen", "--words", "silent,enlist,listen,banana"])
        self.assertEqual(code, 0)
        self.assertEqual(stdout_buf.getvalue().strip(), "silent,enlist")
        self.assertEqual(stderr_buf.getvalue(), "")

        # Failure CLI call returns non-zero and writes actionable error to stderr
        stdout_err = io.StringIO()
        stderr_err = io.StringIO()
        with patch("sys.stdout", stdout_err), patch("sys.stderr", stderr_err):
            fail_code = mod.main(["--query", "listen", "--dict-file", "/nonexistent/dict.txt"])
        self.assertEqual(fail_code, 1)
        self.assertEqual(stdout_err.getvalue(), "")
        self.assertIn("Dictionary file not found", stderr_err.getvalue())


if __name__ == "__main__":
    unittest.main()
