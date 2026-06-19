"""API tests using TestClient backed by a temporary SQLite database."""
from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture()
def client() -> Iterator[TestClient]:
    """Spin up the app against an isolated temp SQLite file (no seed data)."""
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    test_url = f"sqlite:///{db_path}"

    # Point the app at the temp DB before importing modules that read the env.
    os.environ["COINPULSE_DATABASE_URL"] = test_url
    # Tests assert against known data, so skip the startup sample seed.
    os.environ["COINPULSE_SKIP_SEED"] = "1"

    from app import database

    test_engine = create_engine(test_url, connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    database.engine = test_engine
    database.SessionLocal = TestingSession
    database.Base.metadata.create_all(bind=test_engine)

    from app import main

    main.engine = test_engine
    main.SessionLocal = TestingSession

    def override_get_db() -> Iterator:
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[database.get_db] = override_get_db

    with TestClient(main.app) as c:
        yield c

    main.app.dependency_overrides.clear()
    os.remove(db_path)


def _sample(**overrides) -> dict:
    base = {
        "type": "expense",
        "amount": 42.50,
        "category": "Groceries",
        "description": "Weekly groceries",
        "date": "2026-06-01",
    }
    base.update(overrides)
    return base


def test_health(client: TestClient) -> None:
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_transaction(client: TestClient) -> None:
    resp = client.post("/api/transactions", json=_sample())
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["amount"] == 42.50
    assert body["category"] == "Groceries"
    assert body["type"] == "expense"


def test_list_transactions_and_filter(client: TestClient) -> None:
    client.post("/api/transactions", json=_sample(type="income", category="Salary", amount=3000))
    client.post("/api/transactions", json=_sample(type="expense", category="Rent", amount=1200))

    all_resp = client.get("/api/transactions")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 2

    income_only = client.get("/api/transactions", params={"type": "income"})
    assert len(income_only.json()) == 1
    assert income_only.json()[0]["category"] == "Salary"

    by_cat = client.get("/api/transactions", params={"category": "Rent"})
    assert len(by_cat.json()) == 1
    assert by_cat.json()[0]["amount"] == 1200


def test_summary(client: TestClient) -> None:
    client.post("/api/transactions", json=_sample(type="income", category="Salary", amount=5000))
    client.post("/api/transactions", json=_sample(type="expense", category="Rent", amount=1500))
    client.post("/api/transactions", json=_sample(type="expense", category="Food", amount=500))

    resp = client.get("/api/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["totalIncome"] == 5000
    assert data["totalExpenses"] == 2000
    assert data["balance"] == 3000

    categories = {row["category"]: row["amount"] for row in data["byCategory"]}
    assert categories == {"Rent": 1500, "Food": 500}
    assert len(data["overTime"]) >= 1


def test_update_and_delete(client: TestClient) -> None:
    created = client.post("/api/transactions", json=_sample()).json()
    txn_id = created["id"]

    updated = client.put(
        f"/api/transactions/{txn_id}",
        json=_sample(amount=99.99, description="Updated"),
    )
    assert updated.status_code == 200
    assert updated.json()["amount"] == 99.99
    assert updated.json()["description"] == "Updated"

    deleted = client.delete(f"/api/transactions/{txn_id}")
    assert deleted.status_code == 204

    missing = client.get(f"/api/transactions/{txn_id}")
    assert missing.status_code == 404
