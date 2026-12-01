# Palindrome Finder

Palindrome Finder keeps each input word whose lowercase form is unchanged when
reversed. It preserves the original spelling and order. The empty string is a
palindrome through the Python API; the command line reads whitespace-separated
words, so a blank line represents no words.

## Example

```python
from main import find_palindromes

print(find_palindromes(["Level", "cat", "radar"]))
# ['Level', 'radar']
```

## Run

```bash
python3 utilities/Palindrome-Finder/main.py
```

Enter words separated by spaces. The program prints matching words in their
original order and spelling.

## Run tests

```bash
python3 -m unittest discover -s utilities/Palindrome-Finder -p "test_*.py"
```

The API accepts an iterable of strings and uses Python's `str.lower()` for
case normalization. It does not remove punctuation, normalize Unicode
composition, or split multiword phrases.
