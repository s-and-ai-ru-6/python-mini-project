# R26-T039: Word Counter Complexity Experiment

**Student:** Parikshit Malik

**Roll Number:** 2601010246

## Objective

Implement a Word Counter and investigate its computational complexity at three input sizes.

## Implementation

The count_words function splits the input using whitespace, removes surrounding ASCII punctuation, converts words to lowercase and stores frequencies in a dictionary.

The command-line interface is protected by a main guard.

## Test Coverage

- Required tea and coffee example.
- Empty input.
- Case normalization.
- Surrounding punctuation.
- Whitespace.
- Punctuation-only input.
- Single word.
- Internal punctuation.
- Whitespace-only input.
- Import without executing the CLI.

## Complexity Experiment

Three input sizes are used:

- 1,000 words.
- 10,000 words.
- 100,000 words.

The input consists of repetitions of the string "Tea! ".

Five measurements are performed at each size using time.perf_counter.

The median execution time is recorded, and every actual result is compared against an independently specified expected dictionary.

## Complexity Analysis

Average time complexity is O(n), where n is the number of characters.

Auxiliary space complexity is O(n), including temporary tokens and dictionary storage.

For the fixed-length benchmark tokens, the algorithm performs one loop iteration for every word.

## Reproduction Command

`python3 work/R26-T039/check.py`

## Evidence

The results.txt file contains:

- Test inputs.
- Expected results.
- Actual results.
- Benchmark timings.
- Python version.
- Git version.
- Platform details.
- Overall pass/fail status.

## Conclusion

The experiment checks correctness and measures performance across increasing input sizes. The measured results are available in results.txt.