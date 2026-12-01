import importlib.util
from itertools import product
from pathlib import Path
import sys
import types
import unittest
from unittest import mock


GAME_DIR = Path(__file__).resolve().parent
MAIN_PATH = GAME_DIR / "main.py"


class FakeBoard:
    def __init__(self):
        self.game_over_calls = 0

    def game_over(self):
        self.game_over_calls += 1
        return False


class FakeInputHandler:
    def __init__(self, board):
        self.board = board
        self.mouse_calls = 0

    def get_mouse_pos(self):
        self.mouse_calls += 1


class FakeAI:
    def __init__(self, board):
        self.board = board
        self.moves = 0

    def computer_move(self):
        self.moves += 1


class FakeRenderer:
    def __init__(self, input_handler, board, loader):
        self.input_handler = input_handler
        self.board = board
        self.loader = loader
        self.draws = []

    def draw(self, screen):
        self.draws.append(screen)


class FakeLoader:
    pass


class PygameChessMainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fake_pygame = types.ModuleType("pygame")
        fake_pygame.QUIT = "quit"
        fake_pygame.MOUSEBUTTONDOWN = "mouse"
        fake_pygame.KEYDOWN = "key"
        fake_pygame.init = mock.Mock()
        fake_pygame.display = types.SimpleNamespace(set_mode=mock.Mock(return_value=object()))
        fake_pygame.event = types.SimpleNamespace(get=mock.Mock())
        fake_pygame.time = types.SimpleNamespace(wait=mock.Mock())

        modules = {
            "pygame": fake_pygame,
            "loader": types.SimpleNamespace(Loader=FakeLoader),
            "board": types.SimpleNamespace(Board=FakeBoard),
            "input_handler": types.SimpleNamespace(InputHandler=FakeInputHandler),
            "ai": types.SimpleNamespace(AiEngine=FakeAI),
            "renderer": types.SimpleNamespace(Renderer=FakeRenderer),
        }
        with mock.patch.dict(sys.modules, modules):
            spec = importlib.util.spec_from_file_location("pygame_chess_main_under_test", MAIN_PATH)
            cls.main_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.main_module)
        cls.pygame = fake_pygame

    def run_events(self, event_types):
        board = FakeBoard()
        input_handler = FakeInputHandler(board)
        ai = FakeAI(board)
        renderer = FakeRenderer(input_handler, board, FakeLoader())
        screen = object()

        def pygame_main():
            self.pygame.init()
            self.pygame.display.set_mode.return_value = screen
            self.pygame.event.get.return_value = [
                types.SimpleNamespace(type=event_type)
                for event_type in [*event_types, self.pygame.QUIT]
            ]
            with mock.patch.object(self.main_module, "Board", return_value=board), \
                 mock.patch.object(self.main_module, "InputHandler", return_value=input_handler), \
                 mock.patch.object(self.main_module, "AiEngine", return_value=ai), \
                 mock.patch.object(self.main_module, "Renderer", return_value=renderer), \
                 mock.patch.object(self.main_module, "Loader", return_value=FakeLoader()):
                return self.main_module.main()

        result = pygame_main()
        return {
            "result": result,
            "mouse_calls": input_handler.mouse_calls,
            "ai_moves": ai.moves,
            "draws": len(renderer.draws),
            "game_over_checks": board.game_over_calls,
            "waits": self.pygame.time.wait.call_count,
        }

    @staticmethod
    def independent_reference(event_types):
        # A hand-derived trace for a live board: each mouse event is handled once,
        # after the initial draw, each loop draws once and checks game state once.
        mouse_events = sum(event_type == "mouse" for event_type in event_types)
        return {
            "result": None,
            "mouse_calls": mouse_events,
            "ai_moves": mouse_events,
            "draws": 2,
            "game_over_checks": mouse_events * 2 + 1,
            "waits": 0,
        }

    def test_smallest_and_ordinary_event_fixtures(self):
        # The QUIT event is the smallest valid terminating fixture; one mouse
        # click followed by QUIT is the ordinary interaction fixture.
        self.assertEqual(self.run_events([]), self.independent_reference([]))
        ordinary = ["mouse"]
        self.assertEqual(self.run_events(ordinary), self.independent_reference(ordinary))

    def test_reference_table_covers_at_least_twenty_small_event_sequences(self):
        # main's loop starts at games/Pygame-Chess/main.py:19; with the fake
        # board's game_over() fixed false, non-mouse events are ignored and each
        # mouse event produces one input call and one AI call.
        cases = [
            list(sequence)
            for size in range(5)
            for sequence in product(("mouse", "key"), repeat=size)
        ]
        self.assertGreaterEqual(len(cases), 20)
        for event_types in cases:
            with self.subTest(event_types=event_types):
                self.assertEqual(
                    self.run_events(event_types),
                    self.independent_reference(event_types),
                )


if __name__ == "__main__":
    unittest.main()
