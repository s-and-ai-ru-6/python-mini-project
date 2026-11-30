"""Focused verification runner for R26-T047 (math/Projectile-Motion-Game/Projectile-Motion-Game.py::main)."""

from __future__ import annotations

import doctest
import importlib.util
import io
import json
import os
import platform
import re
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("MPLBACKEND", "Agg")

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = Path(__file__).resolve().parent
MODULE_PATH = REPO_ROOT / "math" / "Projectile-Motion-Game" / "Projectile-Motion-Game.py"

PRECONDITIONS = {
    "gravity_constant": "math/Projectile-Motion-Game/Projectile-Motion-Game.py:L14 (`GRAVITY = 9.81`)",
    "main_signature": "math/Projectile-Motion-Game/Projectile-Motion-Game.py:L17 (`def main():`)",
    "exit_choice": "math/Projectile-Motion-Game/Projectile-Motion-Game.py (menu choice `'2'` breaks loop)",
    "speed_bound": "math/Projectile-Motion-Game/Projectile-Motion-Game.py (`speed >= 1`)",
    "angle_bounds": "math/Projectile-Motion-Game/Projectile-Motion-Game.py (`1 <= angle <= 89`)",
}

EXPECTED_EXIT = (
    "==========================================================\n"
    "🚀 WELCOME TO PROJECTILE MOTION CALCULATOR 🚀\n"
    "==========================================================\n"
    "Compute Time of Flight (TOF), Max Height (Hmax), and Range with animation.\n"
    "\n"
    "==========================================================\n"
    "Choose an option:\n"
    "1️⃣  Calculate Projectile Motion\n"
    "2️⃣  Exit\n"
    "\n"
    "👋 Exiting... See you next launch!\n"
    "\n"
)

EXPECTED_ORDINARY = (
    "==========================================================\n"
    "🚀 WELCOME TO PROJECTILE MOTION CALCULATOR 🚀\n"
    "==========================================================\n"
    "Compute Time of Flight (TOF), Max Height (Hmax), and Range with animation.\n"
    "\n"
    "==========================================================\n"
    "Choose an option:\n"
    "1️⃣  Calculate Projectile Motion\n"
    "2️⃣  Exit\n"
    "\n"
    "⏳ Simulating trajectory...\n"
    "\n"
    "📊 Results\n"
    "💠 Time of Flight (TOF) : 2.88 s\n"
    "💠 Max Height (Hmax)    : 10.19 m\n"
    "💠 Horizontal Range     : 40.77 m\n"
    "\n"
    "🖥️  Opening animation window... Close it to return to menu.\n"
    "==========================================================\n"
    "Choose an option:\n"
    "1️⃣  Calculate Projectile Motion\n"
    "2️⃣  Exit\n"
    "\n"
    "👋 Exiting... See you next launch!\n"
    "\n"
)


def load_module():
    spec = importlib.util.spec_from_file_location("projectile_motion_check", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["projectile_motion_check"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    mod = load_module()

    # 1. Smallest valid input: ["2"]
    in_small = iter(["2"])
    out_small = io.StringIO()
    with patch("builtins.input", lambda *_: next(in_small)), redirect_stdout(out_small):
        ret_small = mod.main()
    assert ret_small is None
    assert out_small.getvalue() == EXPECTED_EXIT

    # 2. Ordinary input: ["1", "20", "45", "2"]
    in_ord = iter(["1", "20", "45", "2"])
    out_ord = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(in_ord)),
        patch("time.sleep", return_value=None),
        patch("matplotlib.pyplot.show", return_value=None),
        redirect_stdout(out_ord),
    ):
        ret_ord = mod.main()
    mod.plt.close("all")
    assert ret_ord is None
    assert out_ord.getvalue() == EXPECTED_ORDINARY

    # 3. Execute documented doctest example in main.__doc__
    assert mod.main.__doc__, "main.__doc__ is missing"
    parser = doctest.DocTestParser()
    dt = parser.get_doctest(mod.main.__doc__, {"main": mod.main}, "main", str(MODULE_PATH), 0)
    dt_result = doctest.DocTestRunner().run(dt)
    mod.plt.close("all")
    assert dt_result.attempted > 0 and dt_result.failed == 0, f"Doctest failed: {dt_result}"

    # 4. Native focused pytest run
    pytest_cmd = [sys.executable, "-m", "pytest", "tests/test_projectile_motion.py", "-v"]
    env = os.environ.copy()
    env.update({"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy", "MPLBACKEND": "Agg"})
    proc = subprocess.run(pytest_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode

    match = re.search(r"(\d+)\s+passed", proc.stdout)
    test_count = int(match.group(1)) if match else 0
    assert test_count > 0, f"Expected nonzero passed test count, got:\n{proc.stdout}"

    pytest_ver = subprocess.run(
        [sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True
    ).stdout.strip()

    evidence = {
        "task_id": "R26-T047",
        "target": "math/Projectile-Motion-Game/Projectile-Motion-Game.py::main",
        "preconditions": PRECONDITIONS,
        "checks": [
            {
                "name": "smallest_valid_input",
                "inputs": ["2"],
                "expected_output": EXPECTED_EXIT,
                "actual_output": out_small.getvalue(),
                "passed": out_small.getvalue() == EXPECTED_EXIT,
            },
            {
                "name": "ordinary_input_speed_20_angle_45",
                "inputs": ["1", "20", "45", "2"],
                "expected_intermediate": {
                    "angle_rad": 0.7853981633974483,
                    "flight_time_s": "2.88",
                    "max_height_m": "10.19",
                    "horizontal_range_m": "40.77",
                },
                "expected_output": EXPECTED_ORDINARY,
                "actual_output": out_ord.getvalue(),
                "passed": out_ord.getvalue() == EXPECTED_ORDINARY,
            },
            {
                "name": "doctest_worked_example",
                "attempted": dt_result.attempted,
                "failed": dt_result.failed,
                "passed": dt_result.attempted > 0 and dt_result.failed == 0,
            },
        ],
        "native_check": {
            "command": " ".join(pytest_cmd),
            "returncode": proc.returncode,
            "passed_count": test_count,
            "stdout": proc.stdout.strip(),
        },
        "tool_versions": {
            "python": platform.python_version(),
            "pytest": pytest_ver,
        },
    }

    (WORK_DIR / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"R26-T047 checks PASSED ({test_count} pytest tests passed). Evidence saved to work/R26-T047/evidence.json.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
