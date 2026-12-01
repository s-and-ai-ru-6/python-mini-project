# R26-T044: Simon Says Invariant Testing

**Student:** Parikshit Malik  
**Roll Number:** 2601010246

## Objective

Test the invariant of the Simon Says main function.

## Source

`games/Simon-Says/Simon-Says.py`

## Public behavior

The main function accepts no positional arguments. It receives player input through the console and returns None when the game ends.

The function updates the global game sequence and round counter. External dependencies include random color selection, console input, console output and time delays.

## Invariant

The sequence length must equal the round number after each new color is appended.

The original order of colors must be preserved.

If round n is failed, n - 1 rounds have been completed.

## Source Preconditions

- The color map defines R, B, G and Y as valid colors.
- The sequence starts empty.
- The round counter starts at zero.
- Each round increments the counter and appends one color.
- Player input is validated against the color map.

Exact source line references are recorded by check.py in results.txt.

## Test Cases

### Smallest Case

Random color: R

Player response: B

Expected round: 1

Expected sequence: 🔴

Expected completed rounds: 0

### Ordinary Case

Random colors: R, B, G

Player responses: R, R B, Y

Expected round: 3

Expected sequence: 🔴 🔵 🟢

Expected completed rounds: 2

## Generated Cases

- Random seed: 42
- Generated cases: 100
- Round range: 1 to 10
- Valid colors: R, B, G and Y
- Equivalent inputs are executed twice under controlled external state.

## Mutation Testing

A temporary copy changes the round increment from 1 to 2.

The smallest case detects the mismatch between round number and sequence length.

The original source remains unchanged by the mutation experiment.

## Test Command

`python3 work/R26-T044/check.py`

## Evidence

- results.txt: Inputs, expected results, actual results, source references and tool versions.
- mutant.txt: Deliberate mutation test results.

## Conclusion

The checks verify the sequence-length invariant, color ordering, completed-round count, repeatability and return behavior.