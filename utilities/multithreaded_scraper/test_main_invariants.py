"""Invariant tests for utilities/multithreaded_scraper/main.py::main.

Invariant (documented): main() is a thin CLI wrapper. For any valid argv it
  1. passes URLs, workers, depth and delay to MultithreadedScraper unchanged
     and in order (defaults: 5, 1, 0.2),
  2. hands the scraper's results object to exactly one exporter method,
     export_csv iff --format csv else export_json, with the --output path
     (default scraped_output.json), without modifying or reordering it,
  3. returns None.
All external state (network scraper, file exporter, stdin, stdout) is faked.
"""
import copy
import importlib
import io
import random
import unittest
from contextlib import redirect_stdout
from unittest import mock

M = importlib.import_module("utilities.multithreaded_scraper.main")

RESULTS = [
    {"url": "http://a.test", "title": "A"},
    {"url": "http://b.test", "title": "B"},
]


def run_main(argv, stdin_text=None):
    """Run main() with fakes. Returns (return_value, state)."""
    state = {"scraper_kwargs": None, "calls": [], "results": None}

    class FakeScraper:
        def __init__(self, **kw):
            state["scraper_kwargs"] = kw
            self.failed_urls = set()

        def run(self):
            state["results"] = copy.deepcopy(RESULTS)  # fresh object per run
            state["before"] = copy.deepcopy(state["results"])
            return state["results"]

    class FakeExporter:
        def export_csv(self, results, path):
            state["calls"].append(("csv", results, path))

        def export_json(self, results, path):
            state["calls"].append(("json", results, path))

    patches = [
        mock.patch.object(M, "MultithreadedScraper", FakeScraper),
        mock.patch.object(M, "DataExporter", FakeExporter),
        mock.patch.object(M.sys, "argv", ["main.py"] + argv),
    ]
    if stdin_text is not None:
        patches.append(mock.patch("builtins.input", return_value=stdin_text))
    for p in patches:
        p.start()
    try:
        with redirect_stdout(io.StringIO()):
            ret = M.main()
    finally:
        for p in patches:
            p.stop()
    return ret, state


class LiteralExamples(unittest.TestCase):
    def test_smallest_valid_input(self):
        # SRC: main.py:21 (urls from args.urls), :13/:14/:17 (defaults 5, 1, 0.2),
        #      :15 (default output), :52-53 (json branch when --format is default)
        ret, st = run_main(["http://a.test"])
        self.assertIsNone(ret)
        self.assertEqual(
            st["scraper_kwargs"],
            {"start_urls": ["http://a.test"], "max_workers": 5, "max_depth": 1, "delay": 0.2},
        )
        self.assertEqual(len(st["calls"]), 1)
        kind, results, path = st["calls"][0]
        self.assertEqual((kind, path), ("json", "scraped_output.json"))
        self.assertEqual(results, RESULTS)

    def test_ordinary_input(self):
        # SRC: main.py:13-17 (flags), :50-51 (csv branch), :36-41 (kwargs)
        argv = ["http://b.test", "http://a.test", "-w", "3", "-d", "2",
                "-o", "out.csv", "--format", "csv", "--delay", "0.5"]
        ret, st = run_main(argv)
        self.assertIsNone(ret)
        self.assertEqual(
            st["scraper_kwargs"],
            {"start_urls": ["http://b.test", "http://a.test"], "max_workers": 3,
             "max_depth": 2, "delay": 0.5},
        )
        self.assertEqual([c[0] for c in st["calls"]], ["csv"])
        self.assertEqual(st["calls"][0][2], "out.csv")

    def test_interactive_input_splits_in_order(self):
        # SRC: main.py:22-28
        ret, st = run_main([], stdin_text="  http://x.test http://y.test ")
        self.assertEqual(st["scraper_kwargs"]["start_urls"], ["http://x.test", "http://y.test"])

    def test_empty_interactive_input_exits_zero(self):
        # SRC: main.py:25-27
        with self.assertRaises(SystemExit) as cm:
            run_main([], stdin_text="   ")
        self.assertEqual(cm.exception.code, 0)


class PropertyChecks(unittest.TestCase):
    SEED = 20260101
    CASES = 100

    def test_invariants_over_100_seeded_cases(self):
        rng = random.Random(self.SEED)
        for i in range(self.CASES):
            urls = [f"http://site{rng.randint(0, 99)}.test/p{rng.randint(0, 9)}"
                    for _ in range(rng.randint(1, 5))]
            workers = rng.randint(1, 20)
            depth = rng.randint(0, 5)
            delay = rng.choice([0.0, 0.1, 0.2, 0.5, 1.0])
            fmt = rng.choice(["json", "csv"])
            out = f"out{rng.randint(0, 9)}.{fmt}"
            argv = urls + ["-w", str(workers), "-d", str(depth), "-o", out,
                           "--format", fmt, "--delay", str(delay)]
            expected_kwargs = {"start_urls": urls, "max_workers": workers,
                               "max_depth": depth, "delay": delay}
            expected_kind = "csv" if fmt == "csv" else "json"
            msg = f"case {i}: argv={argv}"

            ret1, s1 = run_main(list(argv))
            ret2, s2 = run_main(list(argv))  # fresh equivalent input

            for ret, st in ((ret1, s1), (ret2, s2)):
                self.assertIsNone(ret, msg)
                self.assertEqual(st["scraper_kwargs"], expected_kwargs, msg)
                self.assertEqual(len(st["calls"]), 1, msg)
                kind, results, path = st["calls"][0]
                self.assertEqual((kind, path), (expected_kind, out), msg)
                self.assertIs(results, st["results"], msg)
                self.assertEqual(results, st["before"], msg)
                self.assertEqual(results, RESULTS, msg)
            self.assertEqual(s1["scraper_kwargs"], s2["scraper_kwargs"], msg)


if __name__ == "__main__":
    unittest.main()
