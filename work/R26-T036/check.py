"""R26-T036 runner. Normal run: python3 work/R26-T036/check.py
Failure proof: python3 work/R26-T036/check.py --self-test"""
import os, pathlib, platform, re, shutil, subprocess, sys, tempfile
from importlib import metadata

ROOT = pathlib.Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "work" / "R26-T036"
CMD = [sys.executable, "-m", "unittest", "discover", "-v",
       "-s", "math/Scientific-Graphing-Calculator", "-p", "test_build_namespace.py"]
ENV = dict(os.environ, MPLBACKEND="Agg")


def run(cwd):
    p = subprocess.run(CMD, cwd=cwd, capture_output=True, text=True, env=ENV)
    out = p.stdout + p.stderr
    m = re.search(r"Ran (\d+) tests?", out)
    return p.returncode, int(m.group(1)) if m else 0, out


def main():
    if "--self-test" in sys.argv:
        tmp = pathlib.Path(tempfile.mkdtemp()) / "copy"
        shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", ".venv", "work"))
        t = tmp / "math/Scientific-Graphing-Calculator/Scientific-Graphing-Calculator.py"
        s = t.read_text()
        old = '    if x_val is not None:\n        names["x"] = x_val'
        assert s.count(old) == 1, "expected lines not found exactly once"
        t.write_text(s.replace(old, '    if x_val:\n        names["x"] = x_val'))
        code, n, out = run(tmp)
        print(out)
        print(f"self-test: broken copy exit={code}, tests={n}")
        sys.exit(0 if code != 0 and n > 0 else 1)
    code, n, out = run(ROOT)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    vers = ", ".join(f"{m} {metadata.version(m)}" for m in ("numpy", "matplotlib"))
    report = (f"command: {' '.join(CMD)}\npython: {platform.python_version()} "
              f"({platform.platform()})\n{vers}\ntests run: {n}\nexit code: {code}\n\n{out}")
    (EVIDENCE / "evidence.txt").write_text(report)
    print(report)
    if n == 0:
        print("ERROR: zero tests ran")
        sys.exit(1)
    sys.exit(code)


if __name__ == "__main__":
    main()
