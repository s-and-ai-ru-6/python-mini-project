
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]

command = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "tests",
    "-p",
    "test_r26_t043.py",
    "-v",
]

result = subprocess.run(
    command,
    cwd=root,
    capture_output=True,
    text=True,
)

print(result.stdout)
print(result.stderr)

results_file = root / "work" / "R26-T043" / "results.txt"

results_file.write_text(
    result.stdout + "\n" + result.stderr,
    encoding="utf-8",
)

sys.exit(result.returncode)
