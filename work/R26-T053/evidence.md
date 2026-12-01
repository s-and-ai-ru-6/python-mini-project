# R26-T053 evidence

- Source precondition: `games/Pygame-Chess/main.py:29` starts the loop and `:31` reads pygame event batches until QUIT or game over.
- Smallest fixture: a single QUIT event. Expected trace: no input or AI call, the initial draw plus one event-loop draw, one final game-over check, and return value `None`.
- Ordinary fixture: one MOUSEBUTTONDOWN followed by QUIT. Expected trace: one input call, one AI move, the initial draw plus one event-loop draw, three game-over checks, and return value `None`.
- Independent reference: hand-calculated event traces for every sequence of zero to four mouse/key events before QUIT (31 cases). Tests ignore no ordering or output properties; they assert the full trace.
- External state: pygame, board, AI, input handler, renderer, and window creation are replaced with deterministic fakes.
- Automated command: `python3 work/R26-T053/check.py` (runs the two focused `unittest` tests with the Python 3.11 standard library).
- Result: 2 focused tests passed (the generated table covers 31 event sequences) using Python 3.11.17.
