# R26-T040: Quick Sort Mutation-Resistant Tests

**Student:** Parikshit Malik

**Roll Number:** 2601010246

## Objective

Strengthen the regression tests of the quick_sort function and demonstrate that the tests detect a plausible one-line defect.

## Source

`math/Quick-Sort/Quick-Sort.py`

The quick_sort function accepts a list of integers and an optional reverse Boolean argument.

It returns a new sorted list without modifying the original input.

The core sorting function does not require external I/O. The interactive CLI is not executed during testing.

## Invariants

- Output must be correctly ordered.
- All input elements must be preserved.
- Duplicate multiplicities must remain unchanged.
- The original input must not be modified.
- The returned list must be a new object.
- Both ascending and descending sorting must be supported.

## Test Cases

| Input | Expected output |
|---|---|
| [3, 1, 2] | [1, 2, 3] |
| [2, 2, 1] | [1, 2, 2] |
| [1, 2, 3] | [1, 2, 3] |
| [3, 2, 1] | [1, 2, 3] |
| [] | [] |
| [5] | [5] |
| [3, 1, 2], descending | [3, 2, 1] |
| [-1, -5, 0] | [-5, -1, 0] |
| [2, 2, 2] | [2, 2, 2] |
| [2, 1] | [1, 2] |

The default ascending interface is also checked separately.

## Mutation Experiment

The original recursive return statement combines the sorted left partition, the pivot and the sorted right partition.

The deliberate mutation removes the pivot from the returned list.

The mutation is performed only in a temporary copy.

## Minimal Failing Input

Input: [2, 1]

Expected output: [1, 2]

Mutated output: [2]

The pivot is lost, violating the multiplicity and output correctness requirements.

A two-element input is minimal because empty and single-element inputs return directly from the base case.

The regression test named test_minimal_pivot_preserved detects this defect.

## Reproduction Command

`python3 work/R26-T040/check.py`

## Evidence

- results.txt: Original test results, inputs, expected values, actual values and tool versions.
- mutant.txt: Deliberate mutation results and detection status.

## Conclusion

The regression checks protect the ordering, multiplicity, return contract and input preservation of Quick Sort.

The original implementation is retained without the deliberate mutation.