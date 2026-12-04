"""A JSON-backed command-line expense tracker.

Run: python Expense_Tracker.py
Set EXPENSE_TRACKER_FILE to override the default data file.
"""
import json
import math
import os
from pathlib import Path
from typing import Any

DATA_FILE = Path(os.environ.get("EXPENSE_TRACKER_FILE", "expense_tracker.json"))


def validate_expense(expense: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(expense, dict):
        raise ValueError("Each expense must be a JSON object.")

    amount = expense.get("amount")
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or not math.isfinite(amount)
        or amount <= 0
    ):
        raise ValueError("Expense amount must be a positive finite number.")

    category = expense.get("category")
    description = expense.get("description")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Expense category cannot be empty.")
    if not isinstance(description, str):
        raise ValueError("Expense description must be text.")

    return {
        "amount": amount,
        "category": category.strip().title(),
        "description": description.strip(),
    }


def load_expenses(path: Path = DATA_FILE) -> list[dict[str, Any]]:
    """Load expenses, supporting the original single-object JSON format."""
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError as exc:
        raise ValueError(f"Expense data file contains invalid JSON: {path}") from exc

    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError("Expense data must be a JSON list.")

    return [validate_expense(item) for item in data]


def save_expenses(expenses: list[dict[str, Any]], path: Path = DATA_FILE) -> None:
    """Write validated records atomically to avoid partial JSON files."""
    validated = [validate_expense(item) for item in expenses]
    temporary_path = path.with_name(path.name + ".tmp")
    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(validated, file, indent=4, ensure_ascii=False)
        file.write("\n")
    temporary_path.replace(path)


def create_expense(amount: float, category: str, description: str) -> dict[str, Any]:
    return validate_expense(
        {"amount": amount, "category": category, "description": description}
    )


def total_expenses(expenses: list[dict[str, Any]]) -> float:
    return sum(item["amount"] for item in expenses)


def totals_by_category(expenses: list[dict[str, Any]]) -> dict[str, float]:
    totals: dict[str, float] = {}
    for item in expenses:
        category = item["category"]
        totals[category] = totals.get(category, 0) + item["amount"]
    return totals


def delete_expenses(
    expenses: list[dict[str, Any]],
    *,
    category: str | None = None,
    amount: float | None = None,
    description: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Delete records matching exactly one criterion."""
    criteria = [category is not None, amount is not None, description is not None]
    if sum(criteria) != 1:
        raise ValueError("Provide exactly one deletion criterion.")

    if category is not None:
        matches = lambda item: item["category"].casefold() == category.strip().casefold()
    elif amount is not None:
        matches = lambda item: item["amount"] == amount
    else:
        matches = lambda item: item["description"].casefold() == description.strip().casefold()

    remaining = [item for item in expenses if not matches(item)]
    return remaining, len(expenses) - len(remaining)


def prompt_for_expense() -> dict[str, Any]:
    try:
        amount = float(input("Expense amount (NGN): ").strip())
    except ValueError as exc:
        raise ValueError("Enter a valid numeric amount.") from exc

    return create_expense(
        amount,
        input("Category: "),
        input("Description: "),
    )


def display_expenses(expenses: list[dict[str, Any]]) -> None:
    if not expenses:
        print("No expenses found.")
        return

    print("\nSaved expenses:")
    for number, item in enumerate(expenses, start=1):
        print(
            f"{number}. NGN {item['amount']:,.2f} | "
            f"{item['category']} | {item['description']}"
        )


def run_cli() -> None:
    try:
        expenses = load_expenses()
    except (ValueError, OSError) as exc:
        print(f"Could not load expenses: {exc}")
        return

    while True:
        print("\n" + "-" * 36)
        print("EXPENSE TRACKER".center(36))
        print("-" * 36)
        print("1. Add expense")
        print("2. View expenses")
        print("3. Calculate totals")
        print("4. Delete expenses")
        print("5. Exit")

        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                expenses.append(prompt_for_expense())
                save_expenses(expenses)
                print("Expense added successfully.")

            elif choice == "2":
                display_expenses(expenses)

            elif choice == "3":
                print(f"Total expenses: NGN {total_expenses(expenses):,.2f}")
                for category, total in totals_by_category(expenses).items():
                    print(f"{category}: NGN {total:,.2f}")

            elif choice == "4":
                criterion = input(
                    "Delete by category, amount, or description? "
                ).strip().lower()
                if criterion == "category":
                    updated, count = delete_expenses(
                        expenses, category=input("Category: ")
                    )
                elif criterion == "amount":
                    updated, count = delete_expenses(
                        expenses, amount=float(input("Amount: "))
                    )
                elif criterion == "description":
                    updated, count = delete_expenses(
                        expenses, description=input("Description: ")
                    )
                else:
                    print("Choose category, amount, or description.")
                    continue

                if count:
                    expenses = updated
                    save_expenses(expenses)
                    print(f"Deleted {count} expense record(s).")
                else:
                    print("No matching expenses were found.")

            elif choice == "5":
                print("Thank you for using the Expense Tracker.")
                break

            else:
                print("Invalid option. Choose a number from 1 to 5.")

        except (ValueError, OSError) as exc:
            print(f"Operation failed: {exc}")


if __name__ == "__main__":
    run_cli()
