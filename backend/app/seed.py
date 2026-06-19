"""Seed the database with sample transactions on first run."""
from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models

# A spread of realistic income/expense entries across recent months so the
# dashboard charts have something interesting to render out of the box.
SAMPLE_TRANSACTIONS: list[dict] = [
    {"type": "income", "amount": 4200.00, "category": "Salary", "description": "Monthly salary", "date": date(2026, 4, 1)},
    {"type": "income", "amount": 4200.00, "category": "Salary", "description": "Monthly salary", "date": date(2026, 5, 1)},
    {"type": "income", "amount": 4200.00, "category": "Salary", "description": "Monthly salary", "date": date(2026, 6, 1)},
    {"type": "income", "amount": 650.00, "category": "Freelance", "description": "Logo design gig", "date": date(2026, 5, 12)},
    {"type": "income", "amount": 120.50, "category": "Investments", "description": "Dividend payout", "date": date(2026, 6, 3)},
    {"type": "expense", "amount": 1450.00, "category": "Rent", "description": "Apartment rent", "date": date(2026, 4, 3)},
    {"type": "expense", "amount": 1450.00, "category": "Rent", "description": "Apartment rent", "date": date(2026, 5, 3)},
    {"type": "expense", "amount": 1450.00, "category": "Rent", "description": "Apartment rent", "date": date(2026, 6, 3)},
    {"type": "expense", "amount": 312.40, "category": "Groceries", "description": "Weekly groceries", "date": date(2026, 4, 9)},
    {"type": "expense", "amount": 287.65, "category": "Groceries", "description": "Weekly groceries", "date": date(2026, 5, 10)},
    {"type": "expense", "amount": 341.20, "category": "Groceries", "description": "Weekly groceries", "date": date(2026, 6, 8)},
    {"type": "expense", "amount": 89.99, "category": "Utilities", "description": "Electricity bill", "date": date(2026, 5, 15)},
    {"type": "expense", "amount": 95.30, "category": "Utilities", "description": "Electricity bill", "date": date(2026, 6, 14)},
    {"type": "expense", "amount": 60.00, "category": "Transport", "description": "Monthly metro pass", "date": date(2026, 4, 1)},
    {"type": "expense", "amount": 60.00, "category": "Transport", "description": "Monthly metro pass", "date": date(2026, 6, 1)},
    {"type": "expense", "amount": 145.75, "category": "Dining", "description": "Dinner with friends", "date": date(2026, 5, 22)},
    {"type": "expense", "amount": 78.40, "category": "Dining", "description": "Brunch", "date": date(2026, 6, 11)},
    {"type": "expense", "amount": 199.00, "category": "Entertainment", "description": "Concert tickets", "date": date(2026, 5, 28)},
    {"type": "expense", "amount": 49.99, "category": "Subscriptions", "description": "Streaming services", "date": date(2026, 6, 2)},
    {"type": "expense", "amount": 210.00, "category": "Shopping", "description": "New running shoes", "date": date(2026, 6, 7)},
]


def seed_if_empty(db: Session) -> int:
    """Insert sample transactions if the table is empty. Returns rows inserted."""
    existing = db.scalar(select(models.Transaction).limit(1))
    if existing is not None:
        return 0

    rows = [models.Transaction(**data) for data in SAMPLE_TRANSACTIONS]
    db.add_all(rows)
    db.commit()
    return len(rows)
