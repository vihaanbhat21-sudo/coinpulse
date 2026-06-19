"""Database engine, session factory, and declarative base for CoinPulse."""
from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# SQLite file lives next to the backend package by default. Override with
# COINPULSE_DATABASE_URL (used by the test suite to point at a temp file).
DATABASE_URL = os.getenv("COINPULSE_DATABASE_URL", "sqlite:///./coinpulse.db")

# check_same_thread is required for SQLite when used across FastAPI threads.
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Declarative base shared by all ORM models."""


def get_db():
    """FastAPI dependency that yields a scoped session and closes it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
