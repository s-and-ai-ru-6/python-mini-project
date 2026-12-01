# R26-T055 evidence

- Source preconditions: `utilities/Tower-of-Hanoi/Tower-of-Hanoi.py:44` initializes three empty towers and `:49` sets fixed A/B/C drawing positions.
- Smallest fixture: start with one disk; expected drawing is one sky-blue rectangle on tower A at `(140, 328, 160, 348)`.
- Ordinary fixture: start with three disks; expected rectangles on tower A are independently calculated for sizes 3, 2, and 1.
- Repeatability: the one-disk fixture is run, then a three-disk fixture with a hint, then the one-disk fixture again. The first and third UI traces must match.
- External GUI state: `main(tk_module=None)` defaults to Tkinter for existing callers and accepts a fresh compatible fake for deterministic tests; no real window is created.
- Automated command: `python3 work/R26-T055/check.py` (runs the focused `unittest` tests with the Python 3.11 standard library).
- Result: 3 focused tests passed using Python 3.11.17.
