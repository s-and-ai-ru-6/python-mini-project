# Gregorian Leap-Year Calendar

Detects Gregorian leap years and looks up the number of days in any month, with actionable validation errors that never mutate caller data or files on failure.

## Run Command

```bash
python3 utilities/Leap-Year-Calendar/main.py --year 2024 --month 2
```

Interactive mode:

```bash
python3 utilities/Leap-Year-Calendar/main.py
```

## Exact Input / Output Examples

### Example 1: Leap-year February (`2024`, month `2`)

```bash
python3 utilities/Leap-Year-Calendar/main.py --year 2024 --month 2
```

Output:
```text
2024-02: 29 days (leap year).
```

### Example 2: Common-year February (`2023`, month `2`) and Century Year (`1900`, `2000`)

```bash
python3 utilities/Leap-Year-Calendar/main.py --year 2023 --month 2
# 2023-02: 28 days (common year).

python3 utilities/Leap-Year-Calendar/main.py --year 1900
# 1900 is not a leap year.

python3 utilities/Leap-Year-Calendar/main.py --year 2000
# 2000 is a leap year.
```

## Supported Limits & Validation

- **Year**: Positive integer (`year >= 1`, `bool` rejected). Invalid types raise `TypeError`; years `< 1` raise `ValueError` with an actionable message.
- **Month**: Integer from `1` to `12` (`bool` rejected). Invalid types raise `TypeError`; out-of-range months raise `ValueError`.
- **Failure safety**: `record_month_lookup` and `write_month_report` validate inputs completely before mutating caller lists or touching output files.

## Tests

```bash
python3 -m unittest discover -s utilities/Leap-Year-Calendar -p "test_*.py"
```
