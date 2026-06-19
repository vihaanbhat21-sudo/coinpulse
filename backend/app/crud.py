"""Data-access and aggregation logic for CoinPulse."""
from __future__ import annotations

from collections import defaultdict
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas


def create_transaction(db: Session, payload: schemas.TransactionCreate) -> models.Transaction:
    txn = models.Transaction(**payload.model_dump())
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


def get_transaction(db: Session, txn_id: int) -> models.Transaction | None:
    return db.get(models.Transaction, txn_id)


def list_transactions(
    db: Session,
    *,
    category: str | None = None,
    type_: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[models.Transaction]:
    stmt = select(models.Transaction)
    if category:
        stmt = stmt.where(models.Transaction.category == category)
    if type_:
        stmt = stmt.where(models.Transaction.type == type_)
    if start_date:
        stmt = stmt.where(models.Transaction.date >= start_date)
    if end_date:
        stmt = stmt.where(models.Transaction.date <= end_date)
    stmt = stmt.order_by(models.Transaction.date.desc(), models.Transaction.id.desc())
    return list(db.scalars(stmt).all())


def update_transaction(
    db: Session, txn: models.Transaction, payload: schemas.TransactionUpdate
) -> models.Transaction:
    for key, value in payload.model_dump().items():
        setattr(txn, key, value)
    db.commit()
    db.refresh(txn)
    return txn


def delete_transaction(db: Session, txn: models.Transaction) -> None:
    db.delete(txn)
    db.commit()


def build_summary(db: Session) -> schemas.Summary:
    txns = db.scalars(select(models.Transaction)).all()

    total_income = sum(t.amount for t in txns if t.type == "income")
    total_expenses = sum(t.amount for t in txns if t.type == "expense")

    # Expense breakdown by category (used for the donut chart).
    by_category: dict[str, float] = defaultdict(float)
    for t in txns:
        if t.type == "expense":
            by_category[t.category] += t.amount

    # Income/expense aggregated per calendar month.
    over_time: dict[str, dict[str, float]] = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
    for t in txns:
        period = t.date.strftime("%Y-%m")
        over_time[period][t.type] += t.amount

    return schemas.Summary(
        balance=round(total_income - total_expenses, 2),
        totalIncome=round(total_income, 2),
        totalExpenses=round(total_expenses, 2),
        byCategory=[
            schemas.CategoryBreakdown(category=c, amount=round(a, 2))
            for c, a in sorted(by_category.items(), key=lambda kv: kv[1], reverse=True)
        ],
        overTime=[
            schemas.TimePoint(
                period=p,
                income=round(v["income"], 2),
                expense=round(v["expense"], 2),
            )
            for p, v in sorted(over_time.items())
        ],
    )
