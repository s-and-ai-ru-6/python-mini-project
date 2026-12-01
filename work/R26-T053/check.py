"""Run focused Pygame Chess main-loop regression tests."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
command = [sys.executable, "-m", "unittest", "discover", "-s", "games/Pygame-Chess", "-p", "test_main.py"]
raise SystemExit(subprocess.run(command, cwd=ROOT).returncode)
