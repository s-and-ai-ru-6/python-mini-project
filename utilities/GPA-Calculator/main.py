#!/usr/bin/env python3
"""Credit-weighted GPA calculator with a supplied grade-point mapping."""

import argparse
import sys
from typing import Iterable, Mapping, Sequence, Tuple

DEFAULT_GRADE_POINTS = {
    "A+": 4.0,
    "A": 4.0,
    "A-": 3.7,
    "B+": 3.3,
    "B": 3.0,
    "B-": 2.7,
    "C+": 2.3,
    "C": 2.0,
    "C-": 1.7,
    "D+": 1.3,
    "D": 1.0,
    "D-": 0.7,
    "F": 0.0,
}


def _validate_courses(
    courses: Iterable[Tuple[str, float]],
    grade_points: Mapping[str, float],
) -> Tuple[list[Tuple[str, float]], float]:
    """Validate course entries against grade_points and return normalized list and total credits."""
    if not grade_points:
        raise ValueError("grade_points mapping must not be empty")

    validated: list[Tuple[str, float]] = []
    total_credits = 0.0

    for grade, credits in courses:
        if grade not in grade_points:
            raise ValueError(f"Unknown grade: {grade!r}")
        if isinstance(credits, bool) or not isinstance(credits, (int, float)):
            raise TypeError(f"Credits must be a number, got {type(credits).__name__}")
        if credits < 0:
            raise ValueError(f"Credits must be non-negative, got {credits}")
        credit_val = float(credits)
        validated.append((grade, credit_val))
        total_credits += credit_val

    if total_credits <= 0:
        raise ValueError("Total credits must be greater than zero")

    return validated, total_credits


def calculate_weighted_gpa(
    courses: Iterable[Tuple[str, float]],
    grade_points: Mapping[str, float] | None = None,
) -> float:
    """Calculate credit-weighted GPA: sum(grade_point * credits) / sum(credits)."""
    mapping = DEFAULT_GRADE_POINTS if grade_points is None else grade_points
    validated, total_credits = _validate_courses(courses, mapping)
    total_quality_points = sum(mapping[grade] * credits for grade, credits in validated)
    return total_quality_points / total_credits


def calculate_gpa_normalized_weights(
    courses: Iterable[Tuple[str, float]],
    grade_points: Mapping[str, float] | None = None,
) -> float:
    """Second simple method: sum(grade_point * (credits / total_credits))."""
    mapping = DEFAULT_GRADE_POINTS if grade_points is None else grade_points
    validated, total_credits = _validate_courses(courses, mapping)
    return sum(mapping[grade] * (credits / total_credits) for grade, credits in validated)


def parse_grade_scale(raw_scale: str) -> dict[str, float]:
    """Parse a comma-separated grade scale like 'A=4,B=3,C=2'."""
    scale: dict[str, float] = {}
    for item in raw_scale.split(","):
        part = item.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"Invalid grade scale entry {part!r}; expected GRADE=POINTS")
        grade, points_str = part.split("=", 1)
        scale[grade.strip()] = float(points_str.strip())
    if not scale:
        raise ValueError("Grade scale must not be empty")
    return scale


def parse_course_arg(raw_course: str) -> Tuple[str, float]:
    """Parse a course argument like 'A:3' into (grade, credits)."""
    if ":" not in raw_course:
        raise ValueError(f"Invalid course entry {raw_course!r}; expected GRADE:CREDITS")
    grade, credits_str = raw_course.split(":", 1)
    return grade.strip(), float(credits_str.strip())


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for the credit-weighted GPA calculator."""
    parser = argparse.ArgumentParser(
        description="Calculate credit-weighted GPA from a supplied grade-point mapping."
    )
    parser.add_argument(
        "--course",
        action="append",
        dest="courses",
        help="Course entry in GRADE:CREDITS format (repeatable, e.g. --course A:3 --course B:1).",
    )
    parser.add_argument(
        "--scale",
        default=None,
        help="Optional comma-separated grade-point mapping, e.g. 'A=4,B=3,C=2,D=1,F=0'.",
    )
    args = parser.parse_args(argv)

    grade_points = parse_grade_scale(args.scale) if args.scale else DEFAULT_GRADE_POINTS

    if args.courses:
        courses = [parse_course_arg(entry) for entry in args.courses]
    else:
        print("🎓 Credit-Weighted GPA Calculator 🎓")
        print("Enter courses as GRADE:CREDITS (blank line to finish):")
        courses = []
        while True:
            raw = input("Course: ").strip()
            if not raw:
                break
            courses.append(parse_course_arg(raw))

    gpa = calculate_weighted_gpa(courses, grade_points=grade_points)
    print(f"Credit-weighted GPA: {gpa:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
