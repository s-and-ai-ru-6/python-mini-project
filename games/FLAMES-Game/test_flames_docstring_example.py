"""Executes the worked example in the docstring of main() in FLAMES-Game.py.

The docstring lists the inputs typed, the order in which letters are removed (the
decisive state transition: the count-out loop) and an output excerpt. These tests
read those three things from main.__doc__, run main() with the documented inputs,
and assert the displayed output and removal order against an independent trace.
"""
import inspect
import re
import unittest
from collections import deque

from test_flames_main_trace import ref_count, run_main


def doc_of_main():
    mod, _, _ = run_main(["a", "b", "n"])
    doc = mod.main.__doc__
    assert doc, "main() has no docstring"
    return inspect.cleandoc(doc)


def documented_inputs(doc):
    m = re.search(r"Inputs typed: (.+)", doc)
    assert m, "docstring has no 'Inputs typed:' line"
    return [part.strip() for part in m.group(1).split("|")]


def documented_excerpt(doc):
    lines = doc.splitlines()
    assert "Output excerpt::" in lines, "docstring has no 'Output excerpt::' block"
    excerpt = []
    for line in lines[lines.index("Output excerpt::") + 1:]:
        if line.startswith("    "):
            excerpt.append(line.strip())
        elif excerpt:
            break
    return excerpt


class DocstringExample(unittest.TestCase):
    def test_documented_example_runs_and_output_matches(self):
        doc = doc_of_main()
        inputs = documented_inputs(doc)
        excerpt = documented_excerpt(doc)
        self.assertEqual(inputs, ["Ram", "Sita", "n"])
        self.assertGreaterEqual(len(excerpt), 5)
        _, ret, out = run_main(inputs)
        self.assertIsNone(ret)
        remaining = iter(out.splitlines())
        for line in excerpt:  # every documented line appears in the real output, in order
            self.assertTrue(any(line == got for got in remaining), f"missing: {line!r}")

    def test_documented_removal_order_matches_independent_trace(self):
        doc = doc_of_main()
        m = re.search(r"Removed in order: (.+)", doc)
        self.assertIsNotNone(m, "docstring has no 'Removed in order:' line")
        documented = [x.strip() for x in m.group(1).split(",")]
        inputs = documented_inputs(doc)
        count = ref_count(inputs[0].lower(), inputs[1].lower())
        d, removed = deque("FLAMES"), []
        while len(d) > 1:
            d.rotate(-(count - 1))
            removed.append(d.popleft())
        self.assertEqual(count, 5)
        self.assertEqual(removed, ["E", "M", "S", "L", "A"])
        self.assertEqual(documented, removed)
        mod, _, _ = run_main(inputs)
        self.assertEqual(mod.result, d[0])
        self.assertEqual(d[0], "F")


if __name__ == "__main__":
    unittest.main()
