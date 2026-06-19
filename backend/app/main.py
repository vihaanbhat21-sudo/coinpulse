"""CoinPulse FastAPI application: transaction CRUD + dashboard summary."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from datetime import date

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import Base, SessionLocal, engine, get_db
from .seed import seed_if_empty


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables and seed sample data on startup."""
    Base.metadata.create_all(bind=engine)
    if os.getenv("COINPULSE_SKIP_SEED") != "1":
        with SessionLocal() as db:
            seed_if_empty(db)
    yield


app = FastAPI(
    title="CoinPulse API",
    description="A personal finance dashboard API: track income & expenses, "
    "then view balance, category breakdowns, and spending over time.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["meta"])
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@app.post(
    "/api/transactions",
    response_model=schemas.TransactionRead,
    status_code=status.HTTP_201_CREATED,
    tags=["transactions"],
)
def create_transaction(
    payload: schemas.TransactionCreate, db: Session = Depends(get_db)
) -> models.Transaction:
    return crud.create_transaction(db, payload)


@app.get(
    "/api/transactions",
    response_model=list[schemas.TransactionRead],
    tags=["transactions"],
)
def list_transactions(
    db: Session = Depends(get_db),
    category: str | None = Query(default=None),
    type: schemas.TransactionType | None = Query(default=None),
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
) -> list[models.Transaction]:
    return crud.list_transactions(
        db,
        category=category,
        type_=type,
        start_date=start_date,
        end_date=end_date,
    )


@app.get(
    "/api/transactions/{txn_id}",
    response_model=schemas.TransactionRead,
    tags=["transactions"],
)
def get_transaction(txn_id: int, db: Session = Depends(get_db)) -> models.Transaction:
    txn = crud.get_transaction(db, txn_id)
    if txn is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return txn


@app.put(
    "/api/transactions/{txn_id}",
    response_model=schemas.TransactionRead,
    tags=["transactions"],
)
def update_transaction(
    txn_id: int,
    payload: schemas.TransactionUpdate,
    db: Session = Depends(get_db),
) -> models.Transaction:
    txn = crud.get_transaction(db, txn_id)
    if txn is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return crud.update_transaction(db, txn, payload)


@app.delete(
    "/api/transactions/{txn_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["transactions"],
)
def delete_transaction(txn_id: int, db: Session = Depends(get_db)) -> None:
    txn = crud.get_transaction(db, txn_id)
    if txn is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    crud.delete_transaction(db, txn)


@app.get("/api/summary", response_model=schemas.Summary, tags=["summary"])
def get_summary(db: Session = Depends(get_db)) -> schemas.Summary:
    return crud.build_summary(db)
