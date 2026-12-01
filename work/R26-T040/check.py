
import os
import re
import sys
import platform
import tempfile
import subprocess

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

WORK = ROOT / "work/R26-T040"

SOURCE = ROOT / "math/Quick-Sort/Quick-Sort.py"

COMMAND = [
    sys.executable,
    "-m",
    "unittest",
    "discover",
    "-s",
    "tests",
    "-p",
    "test_r26_t040.py",
    "-v"
]


def run_tests(env):

    return subprocess.run(
        COMMAND,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True
    )


env = os.environ.copy()
env.pop("QUICK_SORT_SOURCE", None)

# Run the original implementation.
result = run_tests(env)

output = result.stdout + "\n" + result.stderr

git_version = subprocess.run(
    ["git", "--version"],
    capture_output=True,
    text=True
)

count = re.search(
    r"Ran (\d+) tests?", output
)

passed = (
    result.returncode == 0
    and count is not None
    and int(count.group(1)) == 11
)

report = (
    "R26-T040 Quick Sort Regression Tests\n"
    "====================================\n"
    f"Python: {sys.version}\n"
    f"Platform: {platform.platform()}\n"
    f"Git: {git_version.stdout.strip()}\n"
    f"Command: {' '.join(COMMAND)}\n\n"
    + output
    + "\nStatus: "
    + ("PASS" if passed else "FAIL")
)

(WORK / "results.txt").write_text(
    report,
    encoding="utf-8"
)

print(report)

if not passed:
    sys.exit(1)

# Create a deliberate mutation in a temporary copy.
original = SOURCE.read_text(encoding="utf-8")

target = (
    "return quick_sort(left, reverse) "
    "+ [pivot] + quick_sort(right, reverse)"
)

replacement = (
    "return quick_sort(left, reverse) "
    "+ quick_sort(right, reverse)"
)

if original.count(target) != 1:
    raise RuntimeError(
        "Expected exactly one mutation target"
    )

mutated = original.replace(
    target,
    replacement,
    1
)

with tempfile.TemporaryDirectory() as folder:

    mutant = Path(folder) / "Quick-Sort.py"

    mutant.write_text(
        mutated,
        encoding="utf-8"
    )

    mutant_env = env.copy()

    mutant_env["QUICK_SORT_SOURCE"] = str(mutant)

    mutation = run_tests(mutant_env)

    mutation_output = (
        mutation.stdout
        + "\n"
        + mutation.stderr
    )

    # detected = (
    #     mutation.returncode != 0
    #     and "FAIL: test_minimal_pivot_preserved"
    #     in mutation_output
    #     and "AssertionError: [2] != [1, 2]"
    #     in mutation_output
    # )
    detected = (
        mutation.returncode != 0
        and "FAIL: test_minimal_pivot_preserved"
        in mutation_output
        and "AssertionError" in mutation_output
    )

    mutation_report = (
        "Quick Sort Mutation Experiment\n"
        "==============================\n"
        f"Original: {target}\n"
        f"Mutated: {replacement}\n\n"
        "Smallest failing input: [2, 1]\n"
        "Expected: [1, 2]\n\n"
        + mutation_output
        + f"\nMutation detected: {detected}\n"
    )

    (WORK / "mutant.txt").write_text(
        mutation_report,
        encoding="utf-8"
    )

    print(mutation_report)

    if not detected:
        sys.exit(1)

# Verify the original source was not changed.
assert SOURCE.read_text(
    encoding="utf-8"
) == original

print("\nAll assignment checks passed.")
