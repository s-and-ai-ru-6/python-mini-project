"""Regression and correctness tests for games/Minesweeper/minesweeper.py."""

import importlib.util
import io
import random
import sys
from contextlib import redirect_stdout
from pathlib import Path

MODULE_PATH = (
    Path(__file__).resolve().parent.parent
    / "games"
    / "Minesweeper"
    / "minesweeper.py"
)

# Preconditions established by games/Minesweeper/minesweeper.py:
# - Lines 19-29: `NUMBERS = { 0: "⬛", 1: "1️⃣", 2: "2️⃣", 3: "3️⃣", 4: "4️⃣", 5: "5️⃣", 6: "6️⃣", 7: "7️⃣", 8: "8️⃣" }`
# - Lines 49-57: `Minesweeper(size, num_mines)` initializes `size x size` grid, visible, flags
# - Lines 59-67: `place_mines(safe_r, safe_c)` keeps `(safe_r, safe_c)` mine-free (requires num_mines <= size*size - 1)
# - Line 79: `nr, nc = r + dr, c + dc` counts 8-neighbor mines
# - Lines 117-139: `dig(r, c)` flood-fills connected zero cells recursively


def _load_module():
    spec = importlib.util.spec_from_file_location("minesweeper_game", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["minesweeper_game"] = module
    spec.loader.exec_module(module)
    return module


def test_minesweeper_smallest_valid_input():
    mod = _load_module()
    game = mod.Minesweeper(size=1, num_mines=0)
    game.dig(0, 0)

    assert game.grid == [[0]]
    assert game.visible == [[True]]
    assert game.first_click is False
    assert game.game_over is False
    assert game.check_victory() is True

    buf = io.StringIO()
    with redirect_stdout(buf):
        game.print_board()
    assert buf.getvalue() == "   0  \n 0 ⬛ \n"


def test_minesweeper_ordinary_seeded_3x3_board():
    mod = _load_module()
    random.seed(42)
    game = mod.Minesweeper(size=3, num_mines=1)
    game.dig(0, 0)

    expected_grid = [
        [0, 0, 0],
        [1, 1, 0],
        [-1, 1, 0],
    ]
    expected_visible = [
        [True, True, True],
        [True, True, True],
        [False, True, True],
    ]
    assert game.grid == expected_grid
    assert game.visible == expected_visible
    assert game.game_over is False
    assert game.check_victory() is True

    buf = io.StringIO()
    with redirect_stdout(buf):
        game.print_board()
    assert buf.getvalue() == (
        "   0  1  2  \n"
        " 0 ⬛ ⬛ ⬛ \n"
        " 1 1️⃣ 1️⃣ ⬛ \n"
        " 2 ⬜ 1️⃣ ⬛ \n"
    )
