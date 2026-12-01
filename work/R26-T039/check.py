
import subprocess
import sys
import platform
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/R26-T039"

commands = [
    [
        sys.executable,
        "-m",
        "unittest",
        "discover",
        "-s",
        "utilities/Word-Counter",
        "-p",
        "test_*.py",
        "-v"
    ],
    [
        sys.executable,
        "work/R26-T039/benchmark.py"
    ]
]

git_version = subprocess.run(
    ["git", "--version"],
    capture_output=True,
    text=True
)

output = [
    "R26-T039 Word Counter",
    "=" * 45,
    "Python: " + sys.version,
    "Platform: " + platform.platform(),
    git_version.stdout.strip()
]

passed = True

for index, command in enumerate(commands):

    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True
    )

    combined = (
        result.stdout + "\n" + result.stderr
    )

    output.append(
        "\nCommand: " + " ".join(command)
    )

    output.append(combined)

    if result.returncode != 0:
        passed = False

    if index == 0:
        count = re.search(
            r"Ran (\d+) tests?", combined
        )

        if count is None or int(count.group(1)) == 0:
            passed = False

output.append(
    "\nStatus: " + ("PASS" if passed else "FAIL")
)

report = "\n".join(output)

(WORK / "results.txt").write_text(
    report,
    encoding="utf-8"
)

print(report)

sys.exit(0 if passed else 1)
