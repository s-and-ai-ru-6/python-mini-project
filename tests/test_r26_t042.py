import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

path = ROOT / "utilities/Budget-Tracker/budget_tracker.py"

spec = importlib.util.spec_from_file_location(
    "budget_tracker", path
)

budget = importlib.util.module_from_spec(spec)
spec.loader.exec_module(budget)


class TestInitializeFile(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.file = Path(self.temp.name) / "budget.csv"

        self.patcher = patch.object(
            budget, "DATA_FILE", str(self.file)
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_missing_file(self):
        budget.initialize_file()

        with self.file.open(newline="") as file:
            actual = list(csv.reader(file))

        expected = [
            ["id", "date", "type", "category",
             "description", "amount"]
        ]

        self.assertEqual(actual, expected)

    def test_existing_header(self):
        expected = (
            b"id,date,type,category,description,amount\n"
        )

        self.file.write_bytes(expected)
        budget.initialize_file()

        self.assertEqual(
            self.file.read_bytes(), expected
        )

    def test_existing_transaction(self):
        expected = (
            b"id,date,type,category,description,amount\n"
            b"1,2026-12-01,expense,Food,Lunch,100\n"
        )

        self.file.write_bytes(expected)
        budget.initialize_file()

        self.assertEqual(
            self.file.read_bytes(), expected
        )

    def test_repeated_initialization(self):
        budget.initialize_file()
        budget.initialize_file()

        with self.file.open(newline="") as file:
            actual = list(csv.reader(file))

        self.assertEqual(actual, [
            ["id", "date", "type", "category",
             "description", "amount"]
        ])


if __name__ == "__main__":
    unittest.main()