# Word Counter

## Description

A beginner-friendly Python utility that counts the frequency of words in a text.

## Features

- Case-insensitive word counting.
- Whitespace-based tokenization.
- Removal of surrounding ASCII punctuation.
- Preservation of internal punctuation.
- Support for empty input.
- No external dependencies.

## Run Command

`python3 utilities/Word-Counter/main.py`

## Example 1

Input:

`Tea, tea! coffee`

Output:

`{'tea': 2, 'coffee': 1}`

## Example 2

Input: Empty string

Output:

`{}`

## Example 3

Input:

`HELLO Hello hello`

Output:

`{'hello': 3}`

## Supported Limits

The core function accepts Python strings within available memory. The CLI accepts one line of text at a time. Surrounding ASCII punctuation is removed, while internal punctuation and non-ASCII punctuation are preserved.

## Complexity

Average time complexity: O(n).

Auxiliary space complexity: O(n).

Here, n is the number of input characters. Dictionary updates have average constant-time lookup costs, apart from processing and hashing the word itself.

The benchmark measures 1,000, 10,000 and 100,000 words using five repetitions for each size.

## Testing

`python3 -m unittest discover -s utilities/Word-Counter -p "test_*.py"`

## Author

Parikshit Malik

Roll Number: 2601010246

Task ID: R26-T039