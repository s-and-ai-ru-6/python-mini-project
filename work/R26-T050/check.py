"""Run the focused Palindrome Finder unit tests."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
command = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "utilities/Palindrome-Finder",
    "-p",
    "test_*.py",
]
raise SystemExit(subprocess.run(command, cwd=ROOT).returncode)
