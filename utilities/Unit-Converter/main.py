#!/usr/bin/env python3
"""Explicit Celsius/Fahrenheit and kilometre/mile unit converter with named units."""

import argparse
import math
import sys
from typing import Sequence

KM_PER_MILE = 1.609344
ROUND_TRIP_TOLERANCE = 1e-9

UNIT_ALIASES = {
    "c": "C",
    "°c": "C",
    "celsius": "C",
    "f": "F",
    "°f": "F",
    "fahrenheit": "F",
    "km": "km",
    "kilometre": "km",
    "kilometres": "km",
    "kilometer": "km",
    "kilometers": "km",
    "mi": "mi",
    "mile": "mi",
    "miles": "mi",
}

UNIT_CATEGORY = {
    "C": "temperature",
    "F": "temperature",
    "km": "distance",
    "mi": "distance",
}


def _validate_number(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"Value must be a finite number, got {type(value).__name__}")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"Value must be finite, got {value!r}")
    return num


def normalize_unit(unit: str) -> str:
    """Normalize a named unit to canonical form ('C', 'F', 'km', or 'mi')."""
    if not isinstance(unit, str):
        raise TypeError(f"Unit must be a string, got {type(unit).__name__}")
    key = unit.strip().lower()
    if key not in UNIT_ALIASES:
        raise ValueError(
            f"Unknown unit {unit!r}; supported units are C/celsius, F/fahrenheit, km/kilometre, mi/mile."
        )
    return UNIT_ALIASES[key]


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    c = _validate_number(celsius)
    return (c * 9.0 / 5.0) + 32.0


def fahrenheit_to_celsius(fahrenheit: float) -> float:
    """Convert Fahrenheit to Celsius."""
    f = _validate_number(fahrenheit)
    return (f - 32.0) * 5.0 / 9.0


def km_to_miles(kilometres: float) -> float:
    """Convert kilometres to international miles."""
    km = _validate_number(kilometres)
    return km / KM_PER_MILE


def miles_to_km(miles: float) -> float:
    """Convert international miles to kilometres."""
    mi = _validate_number(miles)
    return mi * KM_PER_MILE


def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """Convert *value* from *from_unit* to *to_unit* for temperature or distance."""
    num = _validate_number(value)
    src = normalize_unit(from_unit)
    dst = normalize_unit(to_unit)

    if UNIT_CATEGORY[src] != UNIT_CATEGORY[dst]:
        raise ValueError(f"Incompatible unit conversion: {from_unit!r} -> {to_unit!r}")

    if src == dst:
        return num
    if src == "C" and dst == "F":
        return celsius_to_fahrenheit(num)
    if src == "F" and dst == "C":
        return fahrenheit_to_celsius(num)
    if src == "km" and dst == "mi":
        return km_to_miles(num)
    return miles_to_km(num)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for explicit unit conversions."""
    parser = argparse.ArgumentParser(
        description="Convert between Celsius/Fahrenheit and kilometres/miles."
    )
    parser.add_argument("--value", type=float, help="Numeric value to convert.")
    parser.add_argument("--from", dest="from_unit", help="Source unit (C, F, km, mi).")
    parser.add_argument("--to", dest="to_unit", help="Target unit (C, F, km, mi).")
    args = parser.parse_args(argv)

    if args.value is None or args.from_unit is None or args.to_unit is None:
        print("📏 Unit Converter (C/F, km/mi) 📏")
        value = float(input("Value: ").strip())
        from_unit = input("From unit (C, F, km, mi): ").strip()
        to_unit = input("To unit (C, F, km, mi): ").strip()
    else:
        value = args.value
        from_unit = args.from_unit
        to_unit = args.to_unit

    result = convert_units(value, from_unit, to_unit)
    src = normalize_unit(from_unit)
    dst = normalize_unit(to_unit)
    print(f"{value:g} {src} -> {result:g} {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
