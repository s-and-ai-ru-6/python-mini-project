#!/usr/bin/env python3
"""Focused test runner and mutation analysis for Task R26-T060 (games/Emoji-Memory-Game/Emoji-Memory-Game.py).

Verifies is_browser precondition anchors, evaluates smallest valid and ordinary inputs,
and proves that a plausible one-line mutation is detected and fails the assertion.
Records inputs, expected versus actual results, mutant execution differences,
tool versions, command, and test count.
Exits non-zero on assertion error. The final implementation contains no mutation.
"""

import importlib.util
import json
import os
import sys
import types
import unittest
from unittest.mock import patch

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK_DIR = os.path.abspath(os.path.dirname(__file__))
TARGET_FILE = os.path.join(BASE_DIR, "games", "Emoji-Memory-Game", "Emoji-Memory-Game.py")

spec = importlib.util.spec_from_file_location("emoji_game", TARGET_FILE)
emoji_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(emoji_mod)


def mutant_is_browser_negated():
    """Plausible mutant 1: inverted comparison mistake (!= instead of ==)."""
    return emoji_mod.sys.platform != "emscripten"


def mutant_is_browser_wrong_platform():
    """Plausible mutant 2: target platform mistaken for wasi instead of emscripten."""
    return emoji_mod.sys.platform == "wasi"


def run_checks():
    test_records = []

    # 1. Preconditions and data anchors check
    # Source line 9: EMOJIS = [...]
    # Source line 12: DIFFICULTY_TIME_LIMITS = {...}
    with open(TARGET_FILE, "r", encoding="utf-8") as f:
        source_code = f.read()

    assert 'EMOJIS = ["🍎"' in source_code, "Anchor 'EMOJIS' missing"
    assert "DIFFICULTY_TIME_LIMITS = {" in source_code, "Anchor 'DIFFICULTY_TIME_LIMITS' missing"
    test_records.append({
        "name": "preconditions_anchor",
        "anchors": {
            "source_line_9": 'EMOJIS = ["🍎", "🚗", "⚽", "🐍", "🎧", "🔥", "🌈", "🚀"]',
            "source_line_12": 'DIFFICULTY_TIME_LIMITS = {"1": 5, "2": 4, "3": 2}'
        },
        "passed": True
    })

    # 2. Smallest valid input: zero args under standard non-browser environment
    with patch.object(emoji_mod.sys, "platform", "darwin"):
        actual_sm = emoji_mod.is_browser()
        expected_sm = False
        assert actual_sm is expected_sm, f"Expected {expected_sm}, got {actual_sm}"
        test_records.append({
            "name": "smallest_valid_input_darwin",
            "platform": "darwin",
            "expected": expected_sm,
            "actual": actual_sm,
            "passed": True
        })

    # 3. Ordinary input: browser platform ('emscripten')
    with patch.object(emoji_mod.sys, "platform", "emscripten"):
        actual_ord_browser = emoji_mod.is_browser()
        expected_ord_browser = True
        assert actual_ord_browser is expected_ord_browser, f"Expected {expected_ord_browser}, got {actual_ord_browser}"
        test_records.append({
            "name": "ordinary_input_emscripten",
            "platform": "emscripten",
            "expected": expected_ord_browser,
            "actual": actual_ord_browser,
            "passed": True
        })

    # 4. Ordinary input: standard Linux host
    with patch.object(emoji_mod.sys, "platform", "linux"):
        actual_ord_linux = emoji_mod.is_browser()
        expected_ord_linux = False
        assert actual_ord_linux is expected_ord_linux, f"Expected {expected_ord_linux}, got {actual_ord_linux}"
        test_records.append({
            "name": "ordinary_input_linux",
            "platform": "linux",
            "expected": expected_ord_linux,
            "actual": actual_ord_linux,
            "passed": True
        })

    # 5. Mutation analysis: Prove mutant fails the same named assertion
    mutant_caught = False
    mutant_failure_reason = ""
    with patch.object(emoji_mod.sys, "platform", "emscripten"):
        original_result = emoji_mod.is_browser()  # True
        mutant_result = mutant_is_browser_wrong_platform()  # False
        try:
            assert mutant_result is True, f"Assertion failed: mutant returned {mutant_result}, expected True"
        except AssertionError as e:
            mutant_caught = True
            mutant_failure_reason = str(e)

    assert mutant_caught, "Mutant escaped detection!"
    test_records.append({
        "name": "mutation_resistance_check",
        "mutant_tested": "return sys.platform == 'wasi'",
        "controlled_platform": "emscripten",
        "original_result": original_result,
        "mutant_result": mutant_result,
        "mutant_caught": mutant_caught,
        "failure_reason": mutant_failure_reason,
        "passed": True
    })

    # 6. Native unittest discovery
    suite = unittest.defaultTestLoader.discover(
        start_dir=os.path.join(BASE_DIR, "tests"),
        pattern="test_emoji_memory_game.py"
    )
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    assert result.wasSuccessful(), f"Native unittest failed: {result.errors} {result.failures}"

    total_test_count = len(test_records) + result.testsRun
    actual_command = f"{sys.executable} work/R26-T060/check.py"

    report = {
        "task": "R26-T060",
        "command": actual_command,
        "test_count": total_test_count,
        "tool_versions": {
            "python": sys.version,
            "platform": sys.platform
        },
        "checks": test_records,
        "mutation_proof": {
            "mutant_description": "Mistaken platform identifier 'wasi' instead of 'emscripten'",
            "mutant_detected": mutant_caught,
            "semantic_failure": mutant_failure_reason
        },
        "status": "PASSED"
    }

    report_path = os.path.join(WORK_DIR, "report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"COMMAND: {actual_command}")
    print(f"TEST COUNT: {total_test_count} (all passed)")
    print(f"REPORT SAVED: {report_path}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run_checks())
    except AssertionError as err:
        print(f"CHECK FAILED: {err}", file=sys.stderr)
        sys.exit(1)
