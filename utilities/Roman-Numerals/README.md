# 🔢 Roman Numeral Converter

Converts whole numbers from 1 to 3999 into canonical Roman numerals, and rejects everything else with a message that says what to fix. Python 3.10+, standard library only.

## Run it

    python3 utilities/Roman-Numerals/main.py

Type a number and press Enter. Type `q` (or press Ctrl+D) to quit.

## Use it from Python

    from main import to_roman, convert_many

    to_roman(1994)            # 'MCMXCIV'
    convert_many([1, 4, 9])   # ['I', 'IV', 'IX']

Importing the module never prompts, writes a file or starts the CLI. `convert_many` returns a new list and never modifies the one you pass in.

## Examples

| Number | Roman |
|---|---|
| 1 | I |
| 4 | IV |
| 9 | IX |
| 58 | LVIII |
| 1994 | MCMXCIV |
| 2024 | MMXXIV |
| 3999 | MMMCMXCIX |

## Sample session

    $ python3 utilities/Roman-Numerals/main.py
    ==================================================
    🔢 Roman Numeral Converter 🔢
    ==================================================
    Convert whole numbers from 1 to 3999 into Roman numerals.

    🎯 Enter a number (1-3999) or q to quit: 1994
    ✅ 1994 = MCMXCIV
    🎯 Enter a number (1-3999) or q to quit: 58
    ✅ 58 = LVIII
    🎯 Enter a number (1-3999) or q to quit: 0
    ❌ Cannot convert 0 to a Roman numeral: use a whole number from 1 to 3999.
    🎯 Enter a number (1-3999) or q to quit: abc
    ❌ 'abc' is not a whole number: type digits such as 1994, or q to quit.
    🎯 Enter a number (1-3999) or q to quit: q

    👋 Thanks for using Roman Numeral Converter! Goodbye!

## Supported range and errors

Only whole numbers from 1 to 3999 are supported: Roman numerals have no zero, and the standard symbols stop at MMMCMXCIX. Anything else raises `RomanNumeralError` (a `ValueError`), and nothing is modified:

- `to_roman(0)` gives: Cannot convert 0 to a Roman numeral: use a whole number from 1 to 3999.
- `to_roman(4000)` gives: Cannot convert 4000 to a Roman numeral: use a whole number from 1 to 3999.
- `to_roman("5")` gives: Cannot convert '5' to a Roman numeral: expected a whole number (int), got str.
- `convert_many([1, 4, 0, 9])` names the bad item: "Item at index 2: Cannot convert 0 to a Roman numeral: use a whole number from 1 to 3999."

Floats, booleans, `None` and negative numbers are rejected the same way.

## Run the tests

    python3 -m unittest discover -s utilities/Roman-Numerals -p "test_*.py"

The tests check the numerals for every value from 1 to 3999 against an independent parser, the failure paths (bad input leaves the caller's data and files untouched), that importing has no side effects, and that this README's examples match the real output.
