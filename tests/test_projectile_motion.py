"""Executable documentation and regression tests for Projectile-Motion-Game.py."""

import doctest
import importlib.util
import io
import sys
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = (
    Path(__file__).resolve().parent.parent
    / "math"
    / "Projectile-Motion-Game"
    / "Projectile-Motion-Game.py"
)

# Preconditions established by math/Projectile-Motion-Game/Projectile-Motion-Game.py:
# - Line 14: `GRAVITY = 9.81`
# - Line 17: `def main():` accepts no arguments and returns None
# - Lines 29-33: `choice == "2"` exits immediately
# - Lines 44, 57-61: `speed >= 1` and `1 <= angle <= 89`
# - Lines 70-73: `angle_rad = math.radians(angle)`, TOF, Hmax, Range formulas

EXPECTED_EXIT_ONLY = (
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

EXPECTED_ORDINARY_20_45 = (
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

EXPECTED_MIN_LAUNCH_1_1 = (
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
    "💠 Time of Flight (TOF) : 0.00 s\n"
    "💠 Max Height (Hmax)    : 0.00 m\n"
    "💠 Horizontal Range     : 0.00 m\n"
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


def _load_module():
    spec = importlib.util.spec_from_file_location("projectile_motion_game", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["projectile_motion_game"] = module
    spec.loader.exec_module(module)
    return module


def test_main_smallest_valid_input_exit():
    mod = _load_module()
    inputs = iter(["2"])
    buf = io.StringIO()
    with patch("builtins.input", lambda *_: next(inputs)), redirect_stdout(buf):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_EXIT_ONLY


def test_main_ordinary_input_speed_20_angle_45():
    mod = _load_module()
    inputs = iter(["1", "20", "45", "2"])
    buf = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(inputs)),
        patch("time.sleep", return_value=None),
        patch("matplotlib.pyplot.show", return_value=None),
        redirect_stdout(buf),
    ):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_ORDINARY_20_45
    mod.plt.close("all")


def test_main_smallest_valid_launch_parameters():
    mod = _load_module()
    inputs = iter(["1", "1", "1", "2"])
    buf = io.StringIO()
    with (
        patch("builtins.input", lambda *_: next(inputs)),
        patch("time.sleep", return_value=None),
        patch("matplotlib.pyplot.show", return_value=None),
        redirect_stdout(buf),
    ):
        result = mod.main()
    assert result is None
    assert buf.getvalue() == EXPECTED_MIN_LAUNCH_1_1
    mod.plt.close("all")


def test_main_docstring_worked_example_executes():
    mod = _load_module()
    assert mod.main.__doc__, "main() must provide an executable worked example docstring"
    parser = doctest.DocTestParser()
    tests = parser.get_doctest(mod.main.__doc__, {"main": mod.main, "plt": mod.plt}, "main", str(MODULE_PATH), 0)
    assert len(tests.examples) > 0, "main.__doc__ must contain at least one executable >>> example"
    runner = doctest.DocTestRunner()
    result = runner.run(tests)
    assert result.failed == 0
    assert result.attempted > 0
    mod.plt.close("all")
