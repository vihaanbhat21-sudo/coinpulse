"""Pydantic request/response schemas for CoinPulse."""
from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TransactionType = Literal["income", "expense"]


class TransactionBase(BaseModel):
    type: TransactionType
    amount: float = Field(gt=0, description="Positive amount; sign is derived from `type`.")
    category: str = Field(min_length=1, max_length=64)
    description: str = Field(default="", max_length=255)
    date: date


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(TransactionBase):
    pass


class TransactionRead(TransactionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class CategoryBreakdown(BaseModel):
    category: str
    amount: float


class TimePoint(BaseModel):
    period: str  # YYYY-MM
    income: float
    expense: float


class Summary(BaseModel):
    balance: float
    totalIncome: float
    totalExpenses: float
    byCategory: list[CategoryBreakdown]
    overTime: list[TimePoint]
