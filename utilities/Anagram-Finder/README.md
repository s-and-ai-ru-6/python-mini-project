# 🔤 Anagram Finder

Find dictionary words that have identical lowercase-letter multiplicities to a query word, excluding the query itself.

## Features

- **Exact Letter Multiplicities**: Uses character frequency counts so repeated letters (e.g. `aabb` vs `abbb`) are distinguished accurately.
- **Query Exclusion**: Case-insensitively excludes the query word itself from the results.
- **Import-Safe**: Importing `utilities/Anagram-Finder/main.py` has no I/O or CLI side effects.
- **Actionable Errors & Failure Safety**: Validates queries, dictionary iterables, and files up front so failed runs leave caller lists and existing files completely untouched.

## Supported Limits

- Standard library only (Python 3.10+).
- Alphabetic words up to `256` characters (`MAX_WORD_LENGTH = 256`).
- Dictionary inputs up to `100,000` words (`MAX_DICTIONARY_SIZE = 100_000`).

## Usage

### CLI Mode

```bash
python3 utilities/Anagram-Finder/main.py --query listen --words silent,enlist,listen,banana
```

Expected output:

```text
silent,enlist
```

Using a dictionary file (`words.txt`) and optional output file:

```bash
python3 utilities/Anagram-Finder/main.py --query listen --dict-file words.txt --output matches.txt
```

### Interactive Mode

```bash
python3 utilities/Anagram-Finder/main.py
```

## Running Tests

```bash
python3 -m unittest discover -s utilities/Anagram-Finder -p "test_*.py"
```
