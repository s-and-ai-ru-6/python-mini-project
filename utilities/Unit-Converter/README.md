# Unit Converter (C/F, km/mi)

Converts values between Celsius and Fahrenheit (`C`/`F`) and between kilometres and miles (`km`/`mi`) using explicit named units, rejecting unknown or incompatible units and preserving round trips within `1e-9`.

## Run Command

```bash
python3 utilities/Unit-Converter/main.py --value 0 --from C --to F
```

Interactive mode:

```bash
python3 utilities/Unit-Converter/main.py
```

## Exact Input / Output Examples

```bash
python3 utilities/Unit-Converter/main.py --value 0 --from C --to F
# 0 C -> 32 F

python3 utilities/Unit-Converter/main.py --value -40 --from C --to F
# -40 C -> -40 F

python3 utilities/Unit-Converter/main.py --value 1.609344 --from km --to mi
# 1.60934 km -> 1 mi
```

## Supported Limits & Validation

- **Supported units**: `C` (`celsius`, `°C`), `F` (`fahrenheit`, `°F`), `km` (`kilometre`, `kilometres`, `kilometer`, `kilometers`), `mi` (`mile`, `miles`).
- **Unknown or cross-category units**: Raise `ValueError` (e.g. `K`, `yard`, or `C -> km`).
- **Numeric values**: Must be finite `int` or `float` (excluding `bool`); non-finite or non-numeric values raise `ValueError`/`TypeError`.
- **Round-trip tolerance**: `ROUND_TRIP_TOLERANCE = 1e-9`.

## Tests

```bash
python3 -m unittest discover -s utilities/Unit-Converter -p "test_*.py"
```
