
import importlib.util
import time
import statistics
import platform

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "utilities/Word-Counter/main.py"

spec = importlib.util.spec_from_file_location(
    "word_counter", SOURCE
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def benchmark():

    print("Word Counter Complexity Experiment")
    print("Python:", platform.python_version())
    print("Platform:", platform.platform())

    for n in [1000, 10000, 100000]:

        text = "Tea! " * n

        expected = {"tea": n}
        times = []

        for _ in range(5):

            start = time.perf_counter()

            actual = module.count_words(text)

            end = time.perf_counter()

            if actual != expected:
                raise AssertionError(
                    f"Expected {expected}, got {actual}"
                )

            times.append(end - start)

        median = statistics.median(times)

        print("\nInput size:", n)
        print("Input: 'Tea! ' repeated", n, "times")
        print("Characters:", len(text))
        print("Expected:", expected)
        print("Actual:", actual)
        print("Token iterations:", n)
        print("Repetitions:", len(times))
        print("Median seconds:", f"{median:.8f}")
        print("Status: PASS")


if __name__ == "__main__":
    benchmark()
