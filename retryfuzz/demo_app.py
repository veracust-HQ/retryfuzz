"""Disposable local webhook receiver for exercising retryfuzz; never expose publicly."""
from __future__ import annotations
import asyncio
import os
import sqlite3
from pathlib import Path
import stripe
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

def create_app(*, database: str | Path = "retryfuzz-demo.sqlite3", webhook_secret: str | None = None, enable_test_faults: bool = False) -> FastAPI:
    secret = webhook_secret or os.environ.get("RETRYFUZZ_WEBHOOK_SECRET")
    if not secret:
        raise ValueError("RETRYFUZZ_WEBHOOK_SECRET is required")
    db_path = str(database)
    def connect():
        connection = sqlite3.connect(db_path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        return connection
    with connect() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS processed_events (
                event_id TEXT PRIMARY KEY, event_type TEXT NOT NULL,
                processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT NOT NULL UNIQUE REFERENCES processed_events(event_id),
                payment_intent TEXT NOT NULL, amount_minor INTEGER NOT NULL,
                direction INTEGER NOT NULL CHECK(direction IN (-1, 1))
            );
        """)
    app = FastAPI(title="retryfuzz local Stripe receiver")
    @app.post("/webhooks/stripe")
    async def stripe_webhook(request: Request, stripe_signature: str | None = Header(default=None, alias="Stripe-Signature"), x_retryfuzz_fault: str | None = Header(default=None)):
        if enable_test_faults and x_retryfuzz_fault == "delay":
            await asyncio.sleep(2)
        raw = await request.body()
        try:
            event = stripe.Webhook.construct_event(raw, stripe_signature or "", secret)
        except (ValueError, stripe.SignatureVerificationError):
            raise HTTPException(status_code=400, detail="invalid webhook signature")
        event_id, event_type = str(event["id"]), str(event["type"])
        obj = event["data"]["object"]
        if event_type == "checkout.session.completed":
            amount, direction = int(obj.get("amount_total") or 0), 1
        elif event_type == "charge.refunded":
            amount, direction = int(obj.get("amount_refunded") or obj.get("amount") or 0), -1
        else:
            return JSONResponse({"received": True, "ignored": True})
        if amount <= 0 or amount > 99_999_999:
            raise HTTPException(status_code=400, detail="invalid amount")
        payment_intent = str(obj.get("payment_intent") or "unknown")
        db = connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            inserted = db.execute("INSERT OR IGNORE INTO processed_events(event_id, event_type) VALUES (?, ?)", (event_id, event_type)).rowcount
            if inserted:
                db.execute("INSERT INTO ledger(event_id, payment_intent, amount_minor, direction) VALUES (?, ?, ?, ?)", (event_id, payment_intent, amount, direction))
            if enable_test_faults and x_retryfuzz_fault == "before_commit":
                raise HTTPException(status_code=500, detail="injected rollback")
            db.commit()
        except Exception:
            if db.in_transaction:
                db.rollback()
            raise
        finally:
            db.close()
        if enable_test_faults and x_retryfuzz_fault == "after_commit":
            raise HTTPException(status_code=500, detail="injected post-commit acknowledgement loss")
        return {"received": True, "duplicate": not bool(inserted)}
    @app.get("/test-state/{user_id}")
    async def test_state(user_id: str):
        del user_id
        with connect() as db:
            row = db.execute("SELECT COALESCE(SUM(amount_minor * direction), 0) AS balance, COUNT(*) AS ledger_count FROM ledger").fetchone()
        return {"balance": int(row["balance"]), "ledger_count": int(row["ledger_count"])}
    return app

app = create_app(database=os.environ.get("RETRYFUZZ_DEMO_DB", "retryfuzz-demo.sqlite3"), webhook_secret=os.environ.get("RETRYFUZZ_WEBHOOK_SECRET", "whsec_local_only_change_me"))
