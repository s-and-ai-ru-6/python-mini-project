# R26-T042 – Budget Tracker Boundary Testing

**Student:** Parikshit Malik

## Objective
Test the `initialize_file()` function of the Budget Tracker for boundary conditions.

## Test cases
1. File missing – create the CSV file with headers.
2. Existing header – preserve existing file.
3. Existing transaction – preserve existing transaction data.
4. Repeated initialization – do not duplicate headers.

## Test command
```bash
python3 work/R26-T042/check.py
```

## Results
- Total tests: 4
- Passed: 4
- Failed: 0
- Status: PASS

## Evidence
The test output is saved in `results.txt`.

## Conclusion
The boundary tests passed, confirming that the CSV initialization function correctly handles missing files, existing files, transactions, and repeated calls.