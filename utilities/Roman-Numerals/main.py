"""Roman Numeral Converter: whole numbers 1..3999 to canonical Roman numerals.

Importable core:
    to_roman(number)      -> str   (raises RomanNumeralError for anything unsupported)
    convert_many(numbers) -> list  (new list; the caller's data is never modified)
The interactive CLI lives in main() and only runs when this file is executed.
"""
import re

TITLE = "🔢 Roman Numeral Converter 🔢"
PROMPT = "🎯 Enter a number (1-3999) or q to quit: "
GOODBYE = "👋 Thanks for using Roman Numeral Converter! Goodbye!"

MIN_VALUE = 1
MAX_VALUE = 3999

# Largest to smallest, including the subtractive pairs (CM, CD, XC, XL, IX, IV).
_NUMERALS = (
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
)


class RomanNumeralError(ValueError):
    """Raised when a value cannot be converted; the message says how to fix it."""


def to_roman(number):
    """Return the canonical Roman numeral for a whole number from 1 to 3999.

    >>> to_roman(1994)
    'MCMXCIV'
    """
    # bool is a subclass of int, so reject it explicitly.
    if isinstance(number, bool) or not isinstance(number, int):
        raise RomanNumeralError(
            f"Cannot convert {number!r} to a Roman numeral: "
            f"expected a whole number (int), got {type(number).__name__}."
        )
    if not MIN_VALUE <= number <= MAX_VALUE:
        raise RomanNumeralError(
            f"Cannot convert {number} to a Roman numeral: "
            f"use a whole number from {MIN_VALUE} to {MAX_VALUE}."
        )
    remaining = number
    parts = []
    for value, symbol in _NUMERALS:
        count, remaining = divmod(remaining, value)
        parts.append(symbol * count)
    return "".join(parts)


def convert_many(numbers):
    """Convert every item; return a new list and never modify ``numbers``.

    If an item is bad, nothing is returned and the error names its index.
    """
    result = []
    for index, number in enumerate(numbers):
        try:
            result.append(to_roman(number))
        except RomanNumeralError as error:
            raise RomanNumeralError(f"Item at index {index}: {error}") from error
    return result


def main():
    print("=" * 50)
    print(TITLE)
    print("=" * 50)
    print("Convert whole numbers from 1 to 3999 into Roman numerals.\n")

    while True:
        try:
            raw = input(PROMPT)
        except EOFError:  # input ended (for example, piped input)
            break
        text = raw.strip()
        if text.lower() == "q":
            break
        if not text:
            print("❌ Nothing entered: type a whole number from 1 to 3999, or q to quit.")
            continue
        try:
            number = int(text)
        except ValueError:
            if re.fullmatch(r"[+-]?[0-9]+", text):
                # Valid digits, but Python refuses to parse a huge integer string.
                print("❌ That number is too large: use a whole number from 1 to 3999.")
            else:
                print(f"❌ {text!r} is not a whole number: type digits such as 1994, or q to quit.")
            continue
        try:
            print(f"✅ {number} = {to_roman(number)}")
        except RomanNumeralError as error:
            print(f"❌ {error}")

    print(f"\n{GOODBYE}\n")


if __name__ == "__main__":
    main()
