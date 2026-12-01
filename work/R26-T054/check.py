"""Run focused Text-to-Morse timing invariant tests."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
command = [sys.executable, "-m", "unittest", "discover", "-s", "utilities/Text-to-Morse", "-p", "test_sleep_ms.py"]
raise SystemExit(subprocess.run(command, cwd=ROOT).returncode)
