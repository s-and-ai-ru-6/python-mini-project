import importlib.util
from pathlib import Path
import unittest
from types import SimpleNamespace


MODULE_PATH = Path(__file__).with_name("Tower-of-Hanoi.py")
SPEC = importlib.util.spec_from_file_location("tower_of_hanoi_under_test", MODULE_PATH)
tower_of_hanoi = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tower_of_hanoi)


class FakeWidget:
    def __init__(self, master=None, *, text="", command=None, value="", **kwargs):
        self.master = master
        self.text = text
        self.command = command
        self.value = value
        self.kwargs = kwargs
        self.bound = {}
        self.rectangles = []

    def pack(self, **kwargs):
        return None

    def config(self, **kwargs):
        self.kwargs.update(kwargs)
        if "text" in kwargs:
            self.text = kwargs["text"]

    configure = config

    def get(self):
        return self.value

    def delete(self, start, end=None):
        self.value = ""

    def bind(self, event, callback):
        self.bound[event] = callback

    def create_line(self, *args, **kwargs):
        return None

    def create_rectangle(self, *args, **kwargs):
        self.rectangles.append((args, kwargs))

    def delete_canvas(self, target):
        self.rectangles.clear()


class FakeRoot(FakeWidget):
    def __init__(self, plan):
        super().__init__()
        self.plan = plan
        self.buttons = {}
        self.widgets = []
        self.canvas = None
        self.labels = []
        self.entry = None
        self.event_trace = []

    def title(self, text):
        self.event_trace.append(("title", text))

    def geometry(self, size):
        self.event_trace.append(("geometry", size))

    def mainloop(self):
        actions = self.plan.get("actions", ())
        for action in actions:
            if action == "start":
                self.buttons["START"].command()
            elif action == "hint":
                self.buttons["HINT"].command()
            elif action == "reset":
                self.buttons["RESET"].command()
            elif action == "try_again":
                self.buttons["TRY AGAIN"].command()
            elif action == "click_a":
                self.canvas.bound["<Button-1>"](SimpleNamespace(x=150))
            elif action == "click_c":
                self.canvas.bound["<Button-1>"](SimpleNamespace(x=450))
            self.event_trace.append(action)
        self.plan["snapshot"] = {
            "move_label": self.labels[3].text,
            "feedback_label": self.labels[4].text,
            "hint_label": self.labels[5].text,
            "entry": self.entry.value,
            "rectangles": tuple(
                (args, kwargs.get("fill")) for args, kwargs in self.canvas.rectangles
            ),
            "event_trace": tuple(self.event_trace),
        }


def fake_tk_module(plan):
    root = FakeRoot(plan)

    def make_widget(kind):
        def factory(master=None, **kwargs):
            widget = FakeWidget(master, **kwargs)
            root.widgets.append(widget)
            if kind == "Entry":
                widget.value = plan.get("disk_input", "")
                root.entry = widget
            elif kind == "Canvas":
                root.canvas = widget
                widget.delete = widget.delete_canvas
            elif kind == "Label":
                root.labels.append(widget)
            elif kind == "Button":
                root.buttons[kwargs["text"]] = widget
            return widget
        return factory

    return SimpleNamespace(
        Tk=lambda: root,
        Label=make_widget("Label"),
        Frame=make_widget("Frame"),
        Entry=make_widget("Entry"),
        Canvas=make_widget("Canvas"),
        Button=make_widget("Button"),
        LEFT="left",
        END="end",
    ), root


def run_game(disk_input, actions):
    plan = {"disk_input": str(disk_input), "actions": actions}
    tk_module, root = fake_tk_module(plan)
    tower_of_hanoi.main(tk_module=tk_module)
    return plan["snapshot"]


class TowerOfHanoiRepeatabilityTests(unittest.TestCase):
    def test_smallest_and_ordinary_start_fixtures_have_independent_outputs(self):
        # Source anchors: Tower-of-Hanoi.py:44 declares the initial towers and
        # line 49 fixes A/B/C positions. One disk is minimal; three is ordinary.
        smallest_expected = (
            ((140.0, 328, 160.0, 348), "skyblue"),
        )
        ordinary_expected = (
            ((120.0, 328, 180.0, 348), "skyblue"),
            ((130.0, 308, 170.0, 328), "skyblue"),
            ((140.0, 288, 160.0, 308), "skyblue"),
        )
        self.assertEqual(run_game(1, ["start"])["rectangles"], smallest_expected)
        self.assertEqual(run_game(3, ["start"])["rectangles"], ordinary_expected)

    def test_fixture_repeat_is_identical_after_another_valid_run(self):
        first = run_game(1, ["start"])
        middle = run_game(3, ["start", "hint"])
        repeated = run_game(1, ["start"])
        self.assertEqual(first, repeated)
        self.assertIn("Minimum moves needed for 3 disks: 7", middle["hint_label"])
        self.assertEqual(middle["move_label"], "Moves:0")

    def test_click_move_updates_only_the_fresh_game_state(self):
        result = run_game(1, ["start", "click_a", "click_c"])
        self.assertEqual(result["move_label"], "Moves: 1")
        self.assertIn("Puzzle Solved in 1 moves", result["feedback_label"])


if __name__ == "__main__":
    unittest.main()
