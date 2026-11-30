"""Checks that README.md documents what the code really does (R26-T038)."""
import pathlib
import re
import unittest

from test_main import GOODBYE, PROMPT, load_fresh, run_cli

README = pathlib.Path(__file__).resolve().parent / "README.md"


def text():
    return README.read_text(encoding="utf-8")


def session_block(content):
    """Lines of the indented sample session that starts at the '$ python3 ...' line."""
    lines = content.splitlines()
    start = next(i for i, ln in enumerate(lines)
                 if ln.strip() == "$ python3 utilities/Roman-Numerals/main.py")
    block = []
    for ln in lines[start + 1:]:
        if ln.startswith("    "):
            block.append(ln[4:])
        elif ln.strip() == "":
            block.append("")
        else:
            break
    return block


class ReadmeMatchesCode(unittest.TestCase):
    def setUp(self):
        self.mod = load_fresh()

    def test_example_table_matches_to_roman(self):
        rows = re.findall(r"^\| (\d+) \| ([IVXLCDM]+) \|$", text(), re.M)
        documented = {int(n): r for n, r in rows}
        for n, expected in {1: "I", 4: "IV", 9: "IX", 58: "LVIII", 1994: "MCMXCIV"}.items():
            self.assertEqual(documented.get(n), expected, f"README row for {n}")
        for n, roman in documented.items():
            self.assertEqual(self.mod.to_roman(n), roman, f"README row for {n}")

    def test_documented_error_messages_are_the_real_ones(self):
        content = text()
        for bad in (0, 4000, "5"):
            with self.assertRaises(self.mod.RomanNumeralError) as cm:
                self.mod.to_roman(bad)
            self.assertIn(str(cm.exception), content)

    def test_sample_session_matches_real_cli_output(self):
        block = session_block(text())
        typed = [ln[len(PROMPT):] for ln in block if ln.startswith(PROMPT)]
        self.assertGreaterEqual(len(typed), 3)
        self.assertEqual(typed[-1], "q")
        shown = [ln for ln in block if ln and not ln.startswith(PROMPT)]
        _, lines, _ = run_cli(self.mod, typed)
        self.assertEqual(shown, [ln for ln in lines if ln])
        self.assertIn(GOODBYE, shown)

    def test_run_command_limits_and_test_command_documented(self):
        content = text()
        self.assertIn("python3 utilities/Roman-Numerals/main.py", content)
        self.assertIn('python3 -m unittest discover -s utilities/Roman-Numerals -p "test_*.py"', content)
        self.assertIn("1 to 3999", content)
        self.assertIn("0", content)


if __name__ == "__main__":
    unittest.main()
