# R26-T054 evidence

- Source preconditions: `utilities/Text-to-Morse/Text-to-Morse.py:37` declares the integer duration; line 43 converts it to seconds in one `time.sleep(ms / 1000.0)` call.
- Smallest fixture: `0` ms expects one sleep call with `0.0` seconds.
- Ordinary fixture: `125` ms expects one sleep call with `0.125` seconds.
- Property cases: 100 non-negative durations from a fixed seed (`54`), bounded to 60,000 ms; each must make exactly one sleep call with the converted duration.
- Mutation check: a temporary in-test mutant that divides by 100 instead of 1000 is rejected.
- External clock state: `time.sleep` is mocked; importing the existing script's startup banner is captured, and its `sys.path` mutation is restored by the test loader.
- Automated command: `python3 work/R26-T054/check.py` (runs the focused `unittest` tests with the Python 3.11 standard library).
- Result: 3 focused tests passed, including 100 seeded cases, using Python 3.11.17.
