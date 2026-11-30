# Credit-Weighted GPA Calculator

Calculates credit-weighted GPA from a supplied grade-point mapping (`sum(grade_point * credits) / sum(credits)`), and cross-checks against a normalized-weight sum (`sum(grade_point * (credits / total_credits))`).

## Run Command

```bash
python3 utilities/GPA-Calculator/main.py --scale "A=4,B=3" --course A:3 --course B:1
```

Interactive mode (prompts for `GRADE:CREDITS` lines):

```bash
python3 utilities/GPA-Calculator/main.py
```

## Exact Input / Output Examples

### Example 1: `A=4` for 3 credits and `B=3` for 1 credit

Command:
```bash
python3 utilities/GPA-Calculator/main.py --scale "A=4,B=3" --course A:3 --course B:1
```

Output:
```text
Credit-weighted GPA: 3.75
```

### Example 2: Python API

```python
from main import calculate_weighted_gpa

gpa = calculate_weighted_gpa([("A", 3), ("B", 1)], grade_points={"A": 4.0, "B": 3.0})
# 3.75
```

## Supported Limits & Validation

- **Grade-point mapping**: Must be non-empty; every course grade must exist in the supplied mapping (unknown grades raise `ValueError`).
- **Credits**: Individual course credits must be non-negative numbers (`int` or `float`, excluding `bool`); negative credits raise `ValueError`.
- **Total credits**: Sum of credits across all courses must be strictly greater than `0` (empty course lists or all-zero credits raise `ValueError`).

## Tests

```bash
python3 -m unittest discover -s utilities/GPA-Calculator -p "test_*.py"
```
