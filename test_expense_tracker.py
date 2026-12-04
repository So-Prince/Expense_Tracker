import json
import tempfile
import unittest
from pathlib import Path

from Expense_Tracker import (
    create_expense,
    delete_expenses,
    load_expenses,
    save_expenses,
    total_expenses,
    totals_by_category,
)


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_file = Path(self.temp_dir.name) / "expenses.json"
        self.expenses = [
            create_expense(1200, "food", "Lunch"),
            create_expense(800, "transportation", "Bus fare"),
            create_expense(500, "food", "Snacks"),
        ]

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_expense_normalises_category(self):
        item = create_expense(100, "  food  ", "  Lunch  ")
        self.assertEqual(item["category"], "Food")
        self.assertEqual(item["description"], "Lunch")

    def test_create_expense_rejects_non_positive_amount(self):
        with self.assertRaises(ValueError):
            create_expense(0, "Food", "Lunch")

    def test_create_expense_rejects_empty_category(self):
        with self.assertRaises(ValueError):
            create_expense(100, " ", "Lunch")

    def test_save_and_load_round_trip(self):
        save_expenses(self.expenses, self.data_file)
        self.assertEqual(load_expenses(self.data_file), self.expenses)

    def test_load_missing_file_returns_empty_list(self):
        self.assertEqual(load_expenses(self.data_file), [])

    def test_load_supports_legacy_single_object(self):
        self.data_file.write_text(
            json.dumps({"amount": 25, "category": "food", "description": "Tea"}),
            encoding="utf-8",
        )
        self.assertEqual(len(load_expenses(self.data_file)), 1)

    def test_load_rejects_malformed_json(self):
        self.data_file.write_text("{not-json", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_expenses(self.data_file)

    def test_total_and_category_totals(self):
        self.assertEqual(total_expenses(self.expenses), 2500)
        self.assertEqual(
            totals_by_category(self.expenses),
            {"Food": 1700, "Transportation": 800},
        )

    def test_delete_by_category_is_case_insensitive(self):
        remaining, deleted = delete_expenses(self.expenses, category="food")
        self.assertEqual(deleted, 2)
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0]["category"], "Transportation")

    def test_delete_requires_exactly_one_criterion(self):
        with self.assertRaises(ValueError):
            delete_expenses(self.expenses)


if __name__ == "__main__":
    unittest.main()
