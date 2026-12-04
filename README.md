# Expense Tracker

A Python command-line application for recording expenses and reviewing spending totals by category.

## Features
The current implementation supports:
- Adding expenses with amount, category, and description.
- Saving expense records to JSON.
- Viewing saved expenses.
- Calculating total expenses.
- Summarising spending by category.
- Deleting records by selected fields.

## Technologies
- Python
- JSON file persistence

## Requirements
- Python 3.10 or later recommended.

## Run
    python Expense_Tracker.py

The program stores records in `expense_tracker.json` in the current working directory.

## Data and privacy
Use sample data when demonstrating the project. Do not commit real financial records or personal information to a public repository.

## Suggested engineering improvements
- Use Decimal for monetary values instead of floating-point arithmetic.
- Validate positive amounts and supported categories.
- Give each expense a unique identifier to avoid ambiguous deletion.
- Separate storage, business logic, and CLI interaction.
- Add tests for totals, category summaries, and persistence errors.

## Author
Prince Ofuru Solomon — [GitHub](https://github.com/So-Prince)

*Educational project using local JSON storage; not a financial product.*