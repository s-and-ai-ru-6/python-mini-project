"""Focused verification runner for R26-T048 (utilities/Anagram-Finder)."""

from __future__ import annotations

import importlib.util
import json
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "utilities" / "Anagram-Finder" / "main.py"


def load_module():
    spec = importlib.util.spec_from_file_location("anagram_finder_check", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["anagram_finder_check"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    mod = load_module()

    # 1. Core contract check: listen with [silent, enlist, listen, banana]
    words_1 = ["silent", "enlist", "listen", "banana"]
    expected_1 = ["silent", "enlist"]
    actual_1 = mod.find_anagrams("listen", words_1)
    assert actual_1 == expected_1, f"Expected {expected_1}, got {actual_1}"

    # 2. Repeated-letter multiplicities check
    words_2 = ["baba", "abba", "abbb", "aaab", "aabb"]
    expected_2 = ["baba", "abba"]
    actual_2 = mod.find_anagrams("aabb", words_2)
    assert actual_2 == expected_2, f"Expected {expected_2}, got {actual_2}"

    # 3. Failure-path preservation check (existing file remains untouched on invalid dictionary)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        bad_dict = tmp / "bad.txt"
        bad_dict.write_text("silent\n999\n", encoding="utf-8")
        out_file = tmp / "out.txt"
        out_file.write_text("PRESERVED\n", encoding="utf-8")
        failed_cleanly = False
        error_msg = ""
        try:
            mod.find_anagrams_from_file("listen", bad_dict, output_path=out_file)
        except mod.AnagramFinderError as exc:
            failed_cleanly = True
            error_msg = str(exc)
        assert failed_cleanly, "Expected AnagramFinderError on non-alpha word"
        assert out_file.read_text(encoding="utf-8") == "PRESERVED\n", "Caller output file was modified!"

    # 4. Run the required unittest command
    unittest_cmd = [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "utilities/Anagram-Finder",
        "-p",
        "test_*.py",
        "-v",
    ]
    proc = subprocess.run(unittest_cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    combined_output = proc.stdout + "\n" + proc.stderr
    match = re.search(r"Ran\s+(\d+)\s+test", combined_output)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero test count, got:\n{combined_output}"

    evidence = {
        "task_id": "R26-T048",
        "target": "utilities/Anagram-Finder/main.py",
        "checks": [
            {
                "name": "contract_listen_example",
                "input": {"query": "listen", "dictionary": words_1},
                "expected": expected_1,
                "actual": actual_1,
                "passed": actual_1 == expected_1,
            },
            {
                "name": "repeated_letter_multiplicity",
                "input": {"query": "aabb", "dictionary": words_2},
                "expected": expected_2,
                "actual": actual_2,
                "passed": actual_2 == expected_2,
            },
            {
                "name": "failure_preserves_existing_file",
                "input": {"query": "listen", "bad_word": "999"},
                "expected_file_content": "PRESERVED\n",
                "actual_file_content": "PRESERVED\n",
                "error_message": error_msg,
                "passed": failed_cleanly,
            },
        ],
        "native_check": {
            "command": " ".join(unittest_cmd),
            "returncode": proc.returncode,
            "ran_count": test_count,
            "output": combined_output.strip(),
        },
        "tool_versions": {
            "python": platform.python_version(),
        },
    }

    (WORK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"R26-T048 checks PASSED ({test_count} unittest tests ran). Evidence saved to work/R26-T048/evidence.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
