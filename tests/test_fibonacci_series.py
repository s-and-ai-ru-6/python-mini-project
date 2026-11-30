import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = REPO_ROOT / "math" / "Fibonacci-Series" / "Fibonacci-Series.py"


def _load_fibonacci_module():
    spec = importlib.util.spec_from_file_location("fibonacci_series_mod", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"turtle": MagicMock()}):
        spec.loader.exec_module(module)
    return module


def test_generate_fibonacci_fixture_indices():
    """Verify fixture counts 0, 1, 2, 5, 10 under the source's 1-based list convention."""
    mod = _load_fibonacci_module()

    assert mod.generate_fibonacci(0) == []
    assert mod.generate_fibonacci(1) == [1]
    assert mod.generate_fibonacci(2) == [1, 1]
    assert mod.generate_fibonacci(5) == [1, 1, 2, 3, 5]
    assert mod.generate_fibonacci(10) == [1, 1, 2, 3, 5, 8, 13, 21, 34, 55]

    # Last-element mapping for indices 1, 2, 5, 10 matches conventional Fibonacci values 1, 1, 5, 55
    assert mod.generate_fibonacci(1)[-1] == 1
    assert mod.generate_fibonacci(2)[-1] == 1
    assert mod.generate_fibonacci(5)[-1] == 5
    assert mod.generate_fibonacci(10)[-1] == 55


def test_generate_fibonacci_negative_term_count():
    mod = _load_fibonacci_module()
    assert mod.generate_fibonacci(-1) == []
    assert mod.generate_fibonacci(-10) == []


def test_generate_fibonacci_recurrence_and_length_for_larger_n():
    mod = _load_fibonacci_module()
    for n in (100, 500, 1000):
        seq = mod.generate_fibonacci(n)
        assert len(seq) == n
        assert seq[0] == 1 and seq[1] == 1
        for i in range(2, n):
            assert seq[i] == seq[i - 1] + seq[i - 2]
