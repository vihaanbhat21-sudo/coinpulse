# CoinPulse

> A clean, full-stack personal finance dashboard. Track income and expenses, then watch your balance, category breakdown, and spending trends update in real time.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.118-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3-06B6D4?logo=tailwindcss&logoColor=white)

CoinPulse is a single-user expense tracker built to demonstrate a complete, production-style full-stack application: a typed Python API with a relational data layer on one side, and a modern, responsive React dashboard with live charts on the other.

---

## Screenshot

> _Add a screenshot here once running (`frontend` on `http://localhost:3000`)._

![CoinPulse dashboard](docs/screenshot.png)

---

## Features

- **At-a-glance summary** — current balance, total income, and total expenses as stat cards.
- **Category breakdown** — a donut chart showing where your money goes.
- **Spending over time** — a grouped bar chart comparing income vs. expenses per month.
- **Full CRUD** — add, edit, and delete transactions through a polished modal form.
- **Filtering** — slice transactions by type (income/expense) and category; the API also supports date ranges.
- **Server-side aggregation** — the dashboard summary (balance, by-category, over-time) is computed in the backend, not the browser.
- **Seeded out of the box** — sample data is inserted on first run so the dashboard is never empty.
- **Currency-aware UI** — consistent `Intl.NumberFormat` formatting and timezone-safe dates.
- **Responsive & dark-mode aware** — adapts from mobile to desktop and respects the OS color scheme.

---

## Architecture

```
┌─────────────────────────────┐         HTTP / JSON          ┌──────────────────────────────┐
│      Next.js 15 frontend     │  ───────────────────────▶   │       FastAPI backend         │
│  (App Router, TS, Tailwind)  │                              │                               │
│                              │   GET  /api/summary          │  Pydantic schemas (validation)│
│  • Dashboard page (client)   │   GET  /api/transactions     │  CRUD + aggregation layer     │
│  • Recharts donut + bars     │   POST/PUT/DELETE …          │  SQLAlchemy ORM               │
│  • Typed API client          │  ◀───────────────────────   │           │                   │
└─────────────────────────────┘                              └───────────┼───────────────────┘
                                                                          ▼
                                                                  ┌───────────────┐
                                                                  │  SQLite (file)│
                                                                  └───────────────┘
```

- **Backend** — FastAPI handles routing and validation; SQLAlchemy models persist to a local SQLite file (`coinpulse.db`) that is created and seeded automatically on startup. The `/api/summary` endpoint performs all aggregation (totals, per-category expense breakdown, per-month income/expense series) so the frontend stays thin.
- **Frontend** — A Next.js App Router client page fetches the summary and transactions through a small typed API client, renders stat cards and Recharts visualizations, and manages CRUD through a modal. The API base URL is configurable via `NEXT_PUBLIC_API_BASE_URL`.

---

## Tech Stack

| Layer        | Technology                                            |
| ------------ | ----------------------------------------------------- |
| Frontend     | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, Recharts |
| Backend      | Python, FastAPI, Uvicorn, Pydantic                    |
| Data         | SQLAlchemy ORM + SQLite                               |
| Testing      | Pytest + FastAPI `TestClient`                         |

---

## Getting Started

You'll run **two processes**: the API (port `8000`) and the web app (port `3000`).

### Prerequisites

- Python 3.11+
- Node.js 18+

### 1. Backend (FastAPI + SQLite)

```bash
cd backend

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the API (tables are created and sample data seeded on first run)
uvicorn app.main:app --reload --port 8000
```

The API is now at **http://localhost:8000**. Interactive docs: **http://localhost:8000/docs**.

Run the tests:

```bash
python3 -m pytest
```

### 2. Frontend (Next.js)

In a second terminal:

```bash
cd frontend

# Install dependencies
npm install

# (Optional) point the app at a non-default API URL
cp .env.local.example .env.local   # defaults to http://localhost:8000

# Start the dev server
npm run dev
```

Open **http://localhost:3000**.

To create a production build:

```bash
npm run build && npm start
```

---

## API Reference

Base URL: `http://localhost:8000`

| Method   | Endpoint                  | Description                                                                 |
| -------- | ------------------------- | --------------------------------------------------------------------------- |
| `GET`    | `/api/health`             | Liveness probe → `{ "status": "ok" }`                                        |
| `GET`    | `/api/transactions`       | List transactions. Optional query params: `category`, `type`, `start_date`, `end_date` |
| `POST`   | `/api/transactions`       | Create a transaction                                                         |
| `GET`    | `/api/transactions/{id}`  | Fetch a single transaction                                                   |
| `PUT`    | `/api/transactions/{id}`  | Update a transaction                                                         |
| `DELETE` | `/api/transactions/{id}`  | Delete a transaction                                                         |
| `GET`    | `/api/summary`            | Aggregated dashboard data: `balance`, `totalIncome`, `totalExpenses`, `byCategory[]`, `overTime[]` |

### Transaction shape

```json
{
  "id": 1,
  "type": "expense",
  "amount": 42.5,
  "category": "Groceries",
  "description": "Weekly groceries",
  "date": "2026-06-01",
  "created_at": "2026-06-01T12:00:00Z"
}
```

`type` is one of `"income"` or `"expense"`. `amount` is always a positive number; the sign is derived from `type`.

### Summary shape

```json
{
  "balance": 7090.82,
  "totalIncome": 13370.5,
  "totalExpenses": 6279.68,
  "byCategory": [{ "category": "Rent", "amount": 4350.0 }],
  "overTime": [{ "period": "2026-06", "income": 4320.5, "expense": 2289.33 }]
}
```

---

## Project Structure

```
coinpulse/
├── backend/
│   ├── app/
│   │   ├── main.py        # FastAPI app, routes, CORS, startup seed
│   │   ├── models.py      # SQLAlchemy ORM model
│   │   ├── schemas.py     # Pydantic request/response schemas
│   │   ├── crud.py        # Data access + summary aggregation
│   │   ├── database.py    # Engine, session, declarative base
│   │   ├── seed.py        # First-run sample data
│   │   └── tests/         # Pytest API tests (TestClient + temp SQLite)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/           # App Router: layout + dashboard page
│   │   ├── components/    # StatCard, charts, table, modal
│   │   └── lib/           # API client, types, formatting helpers
│   └── package.json
└── README.md
```

---

## License

Released under the MIT License. Built as a portfolio project.
