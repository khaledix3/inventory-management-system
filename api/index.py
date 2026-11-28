"""Vercel entry point for the public demo: serves the FastAPI app under /api."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

raw = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or ""
for prefix in ("postgresql://", "postgres://"):
    if raw.startswith(prefix):
        raw = "postgresql+psycopg://" + raw[len(prefix):]
os.environ["DATABASE_URL"] = raw

from fastapi import FastAPI  # noqa: E402
from sqlalchemy import text  # noqa: E402

from database import engine  # noqa: E402
from main import app as backend  # noqa: E402

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL CHECK (price > 0),
    quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0)
);
CREATE TABLE IF NOT EXISTS stock_movements (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id),
    movement_type VARCHAR(20) NOT NULL,
    amount INTEGER NOT NULL CHECK (amount > 0),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
"""
SAMPLE = [("Wireless Mouse", 12.5, 40), ("USB-C Cable", 4.0, 120), ("Laptop Stand", 25.0, 8),
          ("Mechanical Keyboard", 55.0, 3), ("27-inch Monitor", 180.0, 12), ("Webcam HD", 35.0, 0)]

_ready = False


def prepare():
    global _ready
    if _ready or not raw:
        return
    with engine.begin() as c:
        for stmt in SCHEMA.split(";"):
            if stmt.strip():
                c.execute(text(stmt))
        if c.execute(text("SELECT COUNT(*) FROM products")).scalar() == 0:
            for name, price, qty in SAMPLE:
                pid = c.execute(text("INSERT INTO products (name, price, quantity) VALUES (:n, :p, :q) RETURNING id"),
                                {"n": name, "p": price, "q": qty}).scalar()
                if qty:
                    c.execute(text("INSERT INTO stock_movements (product_id, movement_type, amount) VALUES (:i, 'stock_in', :q)"),
                              {"i": pid, "q": qty})
    _ready = True


app = FastAPI(title="Inventory demo", docs_url=None, redoc_url=None)


@app.middleware("http")
async def ensure_ready(request, call_next):
    try:
        prepare()
    except Exception:
        pass
    return await call_next(request)


app.mount("/api", backend)
