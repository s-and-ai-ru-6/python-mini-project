import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]

raise SystemExit(subprocess.call([
    sys.executable,
    "-m", "unittest", "discover",
    "-s", "tests",
    "-p", "test_r26_t042.py",
    "-v"
], cwd=root))