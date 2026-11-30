"""Regression tests for games/Rolling-Dice/Rolling-Dice.py."""

import importlib.util
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = (
    Path(__file__).resolve().parent.parent
    / "games"
    / "Rolling-Dice"
    / "Rolling-Dice.py"
)

# Preconditions established by games/Rolling-Dice/Rolling-Dice.py:
# - Line 4: `def main():` accepts no arguments and returns None.
# - Lines 9-16: `dice_emoji = { 1: '⚀', 2: '⚁', 3: '⚂', 4: '⚃', 5: '⚄', 6: '⚅' }`
# - Line 20: `choice = input("🎲 Roll the dice? (y/n): ").lower()`
# - Lines 23-24: `random.randint(1, 6)` sampled twice when choice == "y"
# - Lines 30-32: choice == "n" prints goodbye and breaks loop

EXPECTED_SMALLEST_OUTPUT = (
    "🎲 Dice Rolling Game! 🎲\n"
    "Roll two dice and see what you get!\n"
    "\n"
    "\n"
    "👋 Thanks for playing! See you next time!\n"
    "\n"
)

EXPECTED_ORDINARY_OUTPUT = (
    "🎲 Dice Rolling Game! 🎲\n"
    "Roll two dice and see what you get!\n"
    "\n"
    "\n"
    "🎲 Rolling...\n"
    "Dice 1: 1 ⚀\n"
    "Dice 2: 6 ⚅\n"
    "📊 Total: 7\n"
    "\n"
    "\n"
    "👋 Thanks for playing! See you next time!\n"
    "\n"
)

EXPECTED_INVALID_THEN_ROLL_OUTPUT = (
    "🎲 Dice Rolling Game! 🎲\n"
    "Roll two dice and see what you get!\n"
    "\n"
    "❌ Invalid input!! Please enter 'y' or 'n'.\n"
    "\n"
    "\n"
    "🎲 Rolling...\n"
    "Dice 1: 3 ⚂\n"
    "Dice 2: 4 ⚃\n"
    "📊 Total: 7\n"
    "\n"
    "\n"
    "👋 Thanks for playing! See you next time!\n"
    "\n"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("rolling_dice_game", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["rolling_dice_game"] = module
    spec.loader.exec_module(module)
    return module


def test_main_smallest_valid_input_quit():
    mod = _load_module()
    inputs = iter(["n"])
    buf = io.StringIO()
    with patch("builtins.input", lambda *_: next(inputs)), redirect_stdout(buf):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_SMALLEST_OUTPUT


def test_main_ordinary_input_roll_then_quit():
    mod = _load_module()
    inputs = iter(["Y", "N"])
    rolls = iter([1, 6])
    buf = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(inputs)),
        patch("random.randint", lambda a, b: next(rolls)),
        redirect_stdout(buf),
    ):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_ORDINARY_OUTPUT


def test_main_invalid_choice_then_roll_then_quit():
    mod = _load_module()
    inputs = iter(["maybe", "y", "n"])
    rolls = iter([3, 4])
    buf = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(inputs)),
        patch("random.randint", lambda a, b: next(rolls)),
        redirect_stdout(buf),
    ):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_INVALID_THEN_ROLL_OUTPUT


def test_format_roll_summary_matches_dice_emoji_contract():
    mod = _load_module()
    summary = mod.format_roll_summary(2, 5)
    assert summary == "Dice 1: 2 ⚁\nDice 2: 5 ⚄\n📊 Total: 7\n"
