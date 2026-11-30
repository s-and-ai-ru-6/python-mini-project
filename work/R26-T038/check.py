"""R26-T038 runner. Normal run: python3 work/R26-T038/check.py
Failure proof: python3 work/R26-T038/check.py --self-test"""
import pathlib, platform, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "R26-T038"
CMD = [sys.executable, "-m", "unittest", "discover", "-v",
       "-s", "utilities/Roman-Numerals", "-p", "test_*.py"]


def run(cwd):
    p = subprocess.run(CMD, cwd=cwd, capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r"Ran (\d+) tests?", out)
    return p.returncode, int(m.group(1)) if m else 0, out


def main():
    if "--self-test" in sys.argv:
        tmp = pathlib.Path(tempfile.mkdtemp()) / "copy"
        shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", ".venv", "work"))
        t = tmp / "utilities/Roman-Numerals/main.py"
        s = t.read_text(encoding="utf-8")
        old = "if not MIN_VALUE <= number <= MAX_VALUE:"
        assert s.count(old) == 1, "expected range check not found exactly once"
        t.write_text(s.replace(old, "if not 0 <= number <= MAX_VALUE:"), encoding="utf-8")
        code, n, out = run(tmp)
        print(out)
        print(f"self-test: broken copy exit={code}, tests={n}")
        sys.exit(0 if code != 0 and n > 0 else 1)
    code, n, out = run(ROOT)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    report = (f"command: {' '.join(CMD)}\npython: {platform.python_version()} "
              f"({platform.platform()})\ntests run: {n}\nexit code: {code}\n\n{out}")
    (EVIDENCE / "evidence.txt").write_text(report, encoding="utf-8")
    print(report)
    if n == 0:
        print("ERROR: zero tests ran")
        sys.exit(1)
    sys.exit(code)


if __name__ == "__main__":
    main()
