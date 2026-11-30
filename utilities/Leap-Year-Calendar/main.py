#!/usr/bin/env python3
"""Gregorian leap-year detection and days-in-month lookup utility."""

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

DAYS_BY_MONTH = {
    1: 31,
    2: 28,
    3: 31,
    4: 30,
    5: 31,
    6: 30,
    7: 31,
    8: 31,
    9: 30,
    10: 31,
    11: 30,
    12: 31,
}


def _validate_year(year: int) -> int:
    """Validate Gregorian year (>= 1) with an actionable error message."""
    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError(
            f"Invalid year {year!r} ({type(year).__name__}): pass an integer year >= 1 (e.g. 2024)."
        )
    if year < 1:
        raise ValueError(
            f"Invalid year {year}: Gregorian calendar lookup requires year >= 1 (e.g. 2024)."
        )
    return year


def _validate_month(month: int) -> int:
    """Validate calendar month (1..12) with an actionable error message."""
    if isinstance(month, bool) or not isinstance(month, int):
        raise TypeError(
            f"Invalid month {month!r} ({type(month).__name__}): pass an integer month from 1 to 12."
        )
    if not 1 <= month <= 12:
        raise ValueError(
            f"Invalid month {month}: expected an integer from 1 (January) to 12 (December)."
        )
    return month


def is_leap_year(year: int) -> bool:
    """Return True if *year* is a Gregorian leap year, False otherwise."""
    y = _validate_year(year)
    return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)


def days_in_month(year: int, month: int) -> int:
    """Return the number of days in (*year*, *month*) under the Gregorian calendar."""
    leap = is_leap_year(year)
    m = _validate_month(month)
    if m == 2 and leap:
        return 29
    return DAYS_BY_MONTH[m]


def record_month_lookup(year: int, month: int, history: list[dict]) -> dict:
    """Compute lookup entry and append to *history* only after validation succeeds."""
    entry = {
        "year": _validate_year(year),
        "month": _validate_month(month),
        "is_leap_year": is_leap_year(year),
        "days_in_month": days_in_month(year, month),
    }
    history.append(entry)
    return entry


def write_month_report(year: int, month: int, output_path: str | Path) -> Path:
    """Write a JSON lookup report to *output_path* only after validation succeeds."""
    payload = {
        "year": _validate_year(year),
        "month": _validate_month(month),
        "is_leap_year": is_leap_year(year),
        "days_in_month": days_in_month(year, month),
    }
    target = Path(output_path)
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return target


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for Gregorian leap-year and days-in-month lookup."""
    parser = argparse.ArgumentParser(
        description="Gregorian leap-year detection and days-in-month lookup."
    )
    parser.add_argument("--year", type=int, help="Positive integer year (e.g. 2024).")
    parser.add_argument("--month", type=int, help="Optional month 1..12 (e.g. 2 for February).")
    parser.add_argument("--output", help="Optional JSON output file path (requires --month).")
    args = parser.parse_args(argv)

    if args.year is None:
        print("📅 Gregorian Leap-Year Calendar 📅")
        year = int(input("Enter year (>= 1): ").strip())
        raw_month = input("Enter month 1-12 (or leave blank): ").strip()
        month = int(raw_month) if raw_month else None
    else:
        year = args.year
        month = args.month

    leap = is_leap_year(year)
    if month is None:
        if args.output:
            raise ValueError("--output requires --month to be specified (1..12).")
        print(f"{year} is {'a leap year' if leap else 'not a leap year'}.")
    else:
        days = days_in_month(year, month)
        if args.output:
            write_month_report(year, month, args.output)
        print(
            f"{year}-{month:02d}: {days} days "
            f"({'leap year' if leap else 'common year'})."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
