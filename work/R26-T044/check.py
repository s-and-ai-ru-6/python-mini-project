
import os
import re
import sys
import platform
import tempfile
import subprocess

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "work/R26-T044"
SOURCE = ROOT / "games/Simon-Says/Simon-Says.py"

command = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "tests",
    "-p",
    "test_r26_t044.py",
    "-v"
]

result = subprocess.run(
    command,
    cwd=ROOT,
    capture_output=True,
    text=True
)

output = result.stdout + "\n" + result.stderr

versions = (
    f"Python: {sys.version}\n"
    f"Platform: {platform.platform()}\n"
    f"Command: {' '.join(command)}\n"
    "Random seed: 42\n"
    "Generated cases: 100\n"
)

git_version = subprocess.run(
    ["git", "--version"],
    capture_output=True,
    text=True
)

versions += git_version.stdout

# Record source lines supporting the invariant.
anchors = [
    "color_map = {",
    "sequence = []",
    "round_number = 0",
    "round_number += 1",
    "sequence.append(new_emoji)",
    "valid_input = all",
    "replay_choice = input"
]

versions += "\nSource references:\n"

for number, line in enumerate(
    SOURCE.read_text(encoding="utf-8").splitlines(),
    start=1
):
    if any(anchor in line for anchor in anchors):
        versions += f"Line {number}: {line.strip()}\n"

count = re.search(r"Ran (\d+) tests?", output)

passed = (
    result.returncode == 0
    and count is not None
    and int(count.group(1)) > 0
)

evidence = (
    versions + "\n" + output
    + "\nStatus: " + ("PASS" if passed else "FAIL")
)

(WORK / "results.txt").write_text(
    evidence,
    encoding="utf-8"
)

print(evidence)

if not passed:
    sys.exit(1)

# Test a deliberate defect in a temporary copy.
original = SOURCE.read_text(encoding="utf-8")

if "round_number += 1" not in original:
    raise RuntimeError("Mutation target not found")

mutated = original.replace(
    "round_number += 1",
    "round_number += 2",
    1
)

with tempfile.TemporaryDirectory() as folder:

    mutant = Path(folder) / "Simon-Says.py"

    mutant.write_text(
        mutated,
        encoding="utf-8"
    )

    env = os.environ.copy()
    env["SIMON_SOURCE"] = str(mutant)

    mutation = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True
    )

    mutation_output = (
        mutation.stdout + "\n" + mutation.stderr
    )

    detected = (
        mutation.returncode != 0
        and "AssertionError" in mutation_output
    )

    report = (
        "Mutation: round_number += 1 changed to "
        "round_number += 2\n\n"
        "Expected: tests detect the broken invariant.\n\n"
        + mutation_output
        + "\nMutation detected: "
        + str(detected)
    )

    (WORK / "mutant.txt").write_text(
        report,
        encoding="utf-8"
    )

    print("\nMutation detected:", detected)

    if not detected:
        sys.exit(1)

print("\nAll assignment checks passed.")
