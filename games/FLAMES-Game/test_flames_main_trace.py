"""Behaviour tests for main() in games/FLAMES-Game/FLAMES-Game.py (SRC).
SRC line numbers refer to upstream commit 2a5b4c4, before any edit.
main() takes no arguments, returns None, reads input(), prints, and writes the
module globals declared on SRC:2. All external state (input, stdout) is faked.
"""
import builtins
import importlib.util
import io
import pathlib
import random
import unittest
from collections import Counter, deque
from contextlib import redirect_stdout
from unittest import mock

SRC = pathlib.Path(__file__).resolve().parent / "FLAMES-Game.py"


def run_main(inputs):
    """Load a fresh module, run main() with scripted input; return (module, return value, stdout)."""
    spec = importlib.util.spec_from_file_location("flames_fresh", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    buf = io.StringIO()
    with mock.patch.object(builtins, "input", side_effect=list(inputs)), redirect_stdout(buf):
        ret = mod.main()
    return mod, ret, buf.getvalue()


def ref_count(a, b):
    """Independent count of letters left after cancelling common ones (multiset difference)."""
    ca, cb = Counter(a), Counter(b)
    return sum(((ca - cb) + (cb - ca)).values())


def ref_survivor(count):
    """Independent FLAMES count-out: rotate left count-1, drop the front, repeat."""
    d = deque("FLAMES")
    while len(d) > 1:
        d.rotate(-(count - 1))
        d.popleft()
    return d[0]


class FlamesMain(unittest.TestCase):
    def test_smallest_valid_input(self):
        # Inputs: "a", "b", then "n".  SRC:34-35,41-42 read names; SRC:52-57 no common letters
        # so count = 2; SRC:73-75 total_len 2, matched 0, score 30 + round(0) = 30;
        # SRC:80-86 hand trace removes L, M, S, A, F -> E; SRC:87 mapping['E'] = Enemies.
        mod, ret, out = run_main(["a", "b", "n"])
        self.assertIsNone(ret)
        lines = out.splitlines()
        for expected in [
            "Remaining letters: 2",
            "Names: A & B",
            "Status: 😈 ENEMIES 😈",
            "Rivalry Quotient: 30%",
            "Result: Enemies 😈",
            "A + B",
            "  Total Rounds Played : 1",
            "  Enemies     :  1  █",
            "  Most Common Result  : Enemies 😈",
            "  Avg Score           : 30.0%",
            "👋 Thanks for playing FLAMES! Goodbye!",
        ]:
            self.assertIn(expected, lines)
        self.assertEqual(mod.flames, ["E"])
        self.assertEqual(mod.result, "E")
        self.assertEqual((mod.total_len, mod.matched_chars, mod.score), (2, 0, 30))
        self.assertIs(mod.valid_game, True)

    def test_ordinary_input(self):
        # Inputs: "Ram", "Sita", then "n".  SRC:34,41 lower-case the names; SRC:52-55 only 'a'
        # is common -> r,m + s,i,t left, count = 5; SRC:73-75 total_len 7, matched 2,
        # score 30 + round(20.0) = 50; hand trace removes E, M, S, L, A -> F (Friends).
        mod, ret, out = run_main(["Ram", "Sita", "n"])
        self.assertIsNone(ret)
        lines = out.splitlines()
        for expected in [
            "Remaining letters: 5",
            "Names: Ram & Sita",
            "Status: 🤝 FRIENDS 🤝",
            "Bond Strength: 50%",
            "Result: Friends 🤝",
            "Ram + Sita",
            "  Total Rounds Played : 1",
            "  Friends     :  1  █",
            "  Most Common Result  : Friends 🤝",
            "  Avg Score           : 50.0%",
        ]:
            self.assertIn(expected, lines)
        self.assertEqual(mod.flames, ["F"])
        self.assertEqual(mod.result, "F")
        self.assertEqual((mod.total_len, mod.matched_chars, mod.score), (7, 2, 50))
        self.assertEqual((mod.original_name1, mod.original_name2), ("ram", "sita"))

    def test_degenerate_case_skips_game(self):
        # "ab" and "ba" cancel completely -> count 0 (SRC:62-69); no report, no session stats (SRC:120)
        mod, ret, out = run_main(["ab", "ba", "n"])
        self.assertIn("🚨 DEGENERATE CASE DETECTED! 🚨", out)
        self.assertNotIn("MATCH REPORT CARD", out)
        self.assertNotIn("SESSION STATS", out)
        self.assertIn("👋 Thanks for playing FLAMES! Goodbye!", out.splitlines())
        self.assertIs(mod.valid_game, False)

    def test_invalid_inputs_are_retried(self):
        # SRC:35-37 rejects "a1" and "" for the first name; SRC:114-116 rejects "x" at play-again
        _, _, out = run_main(["a1", "", "a", "b", "x", "n"])
        err = "⚠️ Error: Name must contain only alphabets and cannot be empty! Please try again."
        self.assertEqual(out.count(err), 2)
        self.assertIn("⚠️ Invalid choice. Please enter 'y' or 'n'.", out)
        self.assertIn("Names: A & B", out.splitlines())

    def test_same_inputs_give_identical_output(self):
        # fresh module each time, so no state can leak between runs
        _, _, first = run_main(["Ram", "Sita", "n"])
        _, _, second = run_main(["Ram", "Sita", "n"])
        self.assertEqual(first, second)

    def test_two_rounds_update_session_stats(self):
        # SRC:90-92 add one round per valid game; SRC:122 ties resolve to the first of F,L,A,M,E,S
        _, _, out = run_main(["a", "b", "y", "ram", "sita", "n"])
        lines = out.splitlines()
        for expected in [
            "  Total Rounds Played : 2",
            "  Friends     :  1  █",
            "  Enemies     :  1  █",
            "  Most Common Result  : Friends 🤝",
            "  Avg Score           : 40.0%",
        ]:
            self.assertIn(expected, lines)

    def test_100_seeded_cases_match_independent_count_out(self):
        rng = random.Random(20260103)
        done = 0
        while done < 100:
            a = "".join(rng.choice("abcdefg") for _ in range(rng.randint(1, 6)))
            b = "".join(rng.choice("abcdefg") for _ in range(rng.randint(1, 6)))
            count = ref_count(a, b)
            if count == 0:
                continue  # degenerate pair, covered by its own test
            mod, _, out = run_main([a, b, "n"])
            self.assertEqual(mod.result, ref_survivor(count), f"{a!r} {b!r}")
            self.assertIn(f"Remaining letters: {count}", out.splitlines(), f"{a!r} {b!r}")
            done += 1


if __name__ == "__main__":
    unittest.main()
