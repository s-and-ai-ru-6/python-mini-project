
import os
import sys
import io
import re
import random
import unittest
import importlib.util

from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SOURCE = Path(os.environ.get(
    "SIMON_SOURCE",
    str(ROOT / "games/Simon-Says/Simon-Says.py")
))

COLORS = {
    "R": "🔴",
    "B": "🔵",
    "G": "🟢",
    "Y": "🟡"
}


def load_game():
    spec = importlib.util.spec_from_file_location(
        "simon_game", SOURCE
    )
    game = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(game)
    return game


class TestSimonInvariant(unittest.TestCase):

    def run_game(self, letters, answers):

        game = load_game()

        choices = [COLORS[c] for c in letters]
        original = list(answers)

        output = io.StringIO()

        with patch.object(
            game.random, "choice",
            side_effect=choices
        ) as choose, patch.object(
            game.time, "sleep"
        ), patch.object(
            game, "print_game_over_banner"
        ), patch(
            "builtins.input",
            side_effect=list(answers)
        ) as user_input, redirect_stdout(output):

            result = game.main()

        self.assertEqual(answers, original)
        self.assertEqual(choose.call_count, len(letters))
        self.assertEqual(user_input.call_count, len(answers))

        text = output.getvalue()

        rounds = re.findall(
            r"Round (\d+) \| Sequence Length: (\d+)",
            text
        )

        return (
            result,
            game.round_number,
            list(game.sequence),
            rounds,
            text
        )

    def check_case(self, letters, answers, expected):

        first = self.run_game(letters, list(answers))
        second = self.run_game(letters, list(answers))

        result, number, sequence, rounds, text = first

        print(
            f"\nInput: {answers!r}\n"
            f"Expected: {expected!r}\n"
            f"Actual: {(number, sequence)!r}"
        )

        self.assertIsNone(result)
        self.assertIsInstance(sequence, list)

        self.assertEqual(
            (number, sequence), expected
        )

        expected_rounds = [
            (str(i), str(i))
            for i in range(1, len(letters) + 1)
        ]

        self.assertEqual(rounds, expected_rounds)

        self.assertIn(
            f"Rounds Completed: {len(letters) - 1}\n",
            text
        )

        self.assertIn(
            f"Sequence Length Reached: {len(letters)}\n",
            text
        )

        self.assertEqual(first, second)

    def test_smallest_case(self):

        self.check_case(
            ["R"],
            ["", "B", "N"],
            (1, ["🔴"])
        )

    def test_ordinary_case(self):

        self.check_case(
            ["R", "B", "G"],
            ["", "R", "R B", "Y", "N"],
            (3, ["🔴", "🔵", "🟢"])
        )

    def test_generated_cases(self):

        rng = random.Random(42)

        for case in range(100):

            n = rng.randint(1, 10)

            letters = [
                rng.choice("RBGY")
                for _ in range(n)
            ]

            answers = [""]

            for i in range(1, n):
                answers.append(
                    " ".join(letters[:i])
                )

            wrong = (
                "B" if letters[0] == "R"
                else "R"
            )

            answers.extend([wrong, "N"])

            expected = (
                n,
                [COLORS[c] for c in letters]
            )

            with self.subTest(case=case):
                self.check_case(
                    letters,
                    answers,
                    expected
                )


if __name__ == "__main__":
    unittest.main()
