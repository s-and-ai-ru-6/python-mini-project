"""Focused verification runner for R26-T046 (games/Rolling-Dice/Rolling-Dice.py::main)."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import platform
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "games" / "Rolling-Dice" / "Rolling-Dice.py"

PRECONDITIONS = {
    "main_signature": "games/Rolling-Dice/Rolling-Dice.py:L21 (`def main():` takes no args, returns None)",
    "dice_emoji_anchor": (
        "games/Rolling-Dice/Rolling-Dice.py:L3-L10 "
        "(`DICE_EMOJI = {1: '⚀', 2: '⚁', 3: '⚂', 4: '⚃', 5: '⚄', 6: '⚅'}`; aliased to `dice_emoji` at L26)"
    ),
    "input_prompt": "games/Rolling-Dice/Rolling-Dice.py:L29 (`choice = input(\"🎲 Roll the dice? (y/n): \").lower()`)",
    "roll_random_source": "games/Rolling-Dice/Rolling-Dice.py:L32-L33 (`random.randint(1, 6)`)",
    "quit_branch": "games/Rolling-Dice/Rolling-Dice.py:L37-L39 (`elif choice == \"n\": ... break`)",
}

EXPECTED_SMALLEST = (
    "🎲 Dice Rolling Game! 🎲\n"
    "Roll two dice and see what you get!\n"
    "\n"
    "\n"
    "👋 Thanks for playing! See you next time!\n"
    "\n"
)

EXPECTED_ORDINARY = (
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


def load_module():
    spec = importlib.util.spec_from_file_location("rolling_dice_check", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["rolling_dice_check"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    mod = load_module()

    # 1. Smallest valid input: ["n"]
    inputs_small = iter(["n"])
    out_small = io.StringIO()
    with patch("builtins.input", lambda *_: next(inputs_small)), redirect_stdout(out_small):
        ret_small = mod.main()
    assert ret_small is None
    assert out_small.getvalue() == EXPECTED_SMALLEST

    # 2. Ordinary input: ["Y", "N"] with dice [1, 6]
    inputs_ord = iter(["Y", "N"])
    rolls_ord = iter([1, 6])
    out_ord = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(inputs_ord)),
        patch("random.randint", lambda a, b: next(rolls_ord)),
        redirect_stdout(out_ord),
    ):
        ret_ord = mod.main()
    assert ret_ord is None
    assert out_ord.getvalue() == EXPECTED_ORDINARY

    # 3. Direct helper check
    summary_2_5 = mod.format_roll_summary(2, 5)
    expected_summary = "Dice 1: 2 ⚁\nDice 2: 5 ⚄\n📊 Total: 7\n"
    assert summary_2_5 == expected_summary

    # 4. Native focused pytest run
    pytest_cmd = [sys.executable, "-m", "pytest", "tests/test_rolling_dice.py", "-v"]
    env = os.environ.copy()
    env.update({"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy", "MPLBACKEND": "Agg"})
    proc = subprocess.run(pytest_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero passed test count, got:\n{proc.stdout}"

    pytest_ver = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True
    ).stdout.strip()

    evidence = {
        "task_id": "R26-T046",
        "target": "games/Rolling-Dice/Rolling-Dice.py::main",
        "extracted_responsibility": (
            "Extracted two-dice emoji lookup and roll total formatting into `DICE_EMOJI` "
            "and `format_roll_summary(first_die, second_die)` without changing side effects, "
            "random calls, globals, or output."
        ),
        "preconditions": PRECONDITIONS,
        "checks": [
            {
                "name": "smallest_valid_input",
                "inputs": ["n"],
                "expected_output": EXPECTED_SMALLEST,
                "actual_output": out_small.getvalue(),
                "passed": out_small.getvalue() == EXPECTED_SMALLEST,
            },
            {
                "name": "ordinary_input",
                "inputs": {"prompts": ["Y", "N"], "random_randint": [1, 6]},
                "expected_output": EXPECTED_ORDINARY,
                "actual_output": out_ord.getvalue(),
                "passed": out_ord.getvalue() == EXPECTED_ORDINARY,
            },
            {
                "name": "format_roll_summary",
                "inputs": {"first_die": 2, "second_die": 5},
                "expected_output": expected_summary,
                "actual_output": summary_2_5,
                "passed": summary_2_5 == expected_summary,
            },
        ],
        "native_check": {
            "command": " ".join(pytest_cmd),
            "returncode": proc.returncode,
            "passed_count": test_count,
            "stdout": proc.stdout.strip(),
        },
        "tool_versions": {
            "python": platform.python_version(),
            "pytest": pytest_ver,
        },
    }

    (WORK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"R26-T046 checks PASSED ({test_count} pytest tests passed). Evidence saved to work/R26-T046/evidence.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
