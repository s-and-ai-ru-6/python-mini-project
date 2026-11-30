import math
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import main as unit_main  # noqa: E402


def _assert_temperature_contract(convert_fn):
    """Oracle assertions for temperature conversion."""
    assert math.isclose(convert_fn(0, "C", "F"), 32.0, abs_tol=unit_main.ROUND_TRIP_TOLERANCE)
    assert math.isclose(convert_fn(-40, "C", "F"), -40.0, abs_tol=unit_main.ROUND_TRIP_TOLERANCE)
    assert math.isclose(convert_fn(32, "F", "C"), 0.0, abs_tol=unit_main.ROUND_TRIP_TOLERANCE)


def _mutant_convert_units_flipped_condition(value: float, from_unit: str, to_unit: str) -> float:
    """Deliberate mutant: negates the decisive `dst == 'F'` condition in C->F dispatch."""
    num = unit_main._validate_number(value)
    src = unit_main.normalize_unit(from_unit)
    dst = unit_main.normalize_unit(to_unit)
    if unit_main.UNIT_CATEGORY[src] != unit_main.UNIT_CATEGORY[dst]:
        raise ValueError(f"Incompatible unit conversion: {from_unit!r} -> {to_unit!r}")
    if src == dst:
        return num
    # Deliberate mutant of the decisive condition (`dst == "F"` -> `dst != "F"`):
    if src == "C" and dst != "F":
        return unit_main.celsius_to_fahrenheit(num)
    if src == "F" and dst == "C":
        return unit_main.fahrenheit_to_celsius(num)
    if src == "km" and dst == "mi":
        return unit_main.km_to_miles(num)
    return unit_main.miles_to_km(num)


class TestUnitConverter(unittest.TestCase):
    def test_known_temperature_points(self):
        self.assertEqual(unit_main.convert_units(0, "C", "F"), 32.0)
        self.assertEqual(unit_main.convert_units(-40, "C", "F"), -40.0)
        self.assertEqual(unit_main.convert_units(100, "celsius", "fahrenheit"), 212.0)
        self.assertEqual(unit_main.convert_units(32, "F", "C"), 0.0)
        _assert_temperature_contract(unit_main.convert_units)

    def test_known_distance_points(self):
        self.assertAlmostEqual(
            unit_main.convert_units(1.609344, "km", "mi"),
            1.0,
            delta=unit_main.ROUND_TRIP_TOLERANCE,
        )
        self.assertAlmostEqual(
            unit_main.convert_units(1.0, "mile", "kilometre"),
            1.609344,
            delta=unit_main.ROUND_TRIP_TOLERANCE,
        )

    def test_round_trips_within_tolerance(self):
        for temp in (-40.0, 0.0, 21.5, 100.0):
            f = unit_main.convert_units(temp, "C", "F")
            c_back = unit_main.convert_units(f, "F", "C")
            self.assertAlmostEqual(c_back, temp, delta=unit_main.ROUND_TRIP_TOLERANCE)

        for dist in (0.0, 1.0, 5.0, 42.195):
            mi = unit_main.convert_units(dist, "km", "mi")
            km_back = unit_main.convert_units(mi, "mi", "km")
            self.assertAlmostEqual(km_back, dist, delta=unit_main.ROUND_TRIP_TOLERANCE)

    def test_unknown_and_incompatible_units_fail(self):
        with self.assertRaises(ValueError):
            unit_main.convert_units(10, "K", "C")
        with self.assertRaises(ValueError):
            unit_main.convert_units(10, "C", "yard")
        with self.assertRaises(ValueError):
            unit_main.convert_units(10, "C", "km")

    def test_deliberate_mutant_is_rejected(self):
        with self.assertRaises(AssertionError):
            _assert_temperature_contract(_mutant_convert_units_flipped_condition)

    def test_cli_runs_under_main_guard(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(MODULE_DIR / "main.py"),
                "--value",
                "0",
                "--from",
                "C",
                "--to",
                "F",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("0 C -> 32 F", proc.stdout)


if __name__ == "__main__":
    unittest.main()
