"""Runs the R26-T035 checks, records evidence, and exits non-zero on any failure.
Usage:  python3 work/R26-T035/check.py             (normal run)
        python3 work/R26-T035/check.py --self-test (proves the check fails when is_prime is broken)
"""
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "R26-T035"
CMD = [sys.executable, "-m", "unittest", "discover", "-v",
       "-s", "math/Prime-Number-Analyzer",
       "-p", "test_is_prime_repeatability.py"]


def run(cwd):
    p = subprocess.run(CMD, cwd=cwd, capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r"Ran (\d+) tests?", out)
    return p.returncode, int(m.group(1)) if m else 0, out


def main():
    if "--self-test" in sys.argv:
        tmp = pathlib.Path(tempfile.mkdtemp()) / "copy"
        shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", ".venv", "work"))
        target = tmp / "math/Prime-Number-Analyzer/Prime-Number-Analyzer.py"
        src = target.read_text()
        old = "    if num < 2:\n        return False\n    if num == 2:"
        new = "    if num < 1:\n        return False\n    if num == 2:"
        assert src.count(old) == 1, "expected is_prime lines not found exactly once"
        target.write_text(src.replace(old, new))  # makes is_prime(1) wrongly True
        code, n, out = run(tmp)
        print(out)
        print(f"self-test: broken copy exit={code}, tests={n}")
        sys.exit(0 if code != 0 and n > 0 else 1)  # success means the check caught the break

    code, n, out = run(ROOT)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    report = (f"command: {' '.join(CMD)}\n"
              f"python: {platform.python_version()} ({platform.platform()})\n"
              f"tests run: {n}\nexit code: {code}\n\n{out}")
    (EVIDENCE / "evidence.txt").write_text(report)
    print(report)
    if n == 0:
        print("ERROR: zero tests ran")
        sys.exit(1)
    sys.exit(code)


if __name__ == "__main__":
    main()
