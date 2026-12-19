from __future__ import annotations

import hashlib
import hmac
import json
import time
import uuid

from .models import WebhookEvent


def build_event(
    gateway: str,
    kind: str,
    *,
    payment_id: str | None = None,
    user_id: str = "retryfuzz-demo",
    amount_minor: int = 1000,
    secret: str | None = None,
) -> WebhookEvent:
    """Build a synthetic Stripe event and, when configured, its webhook signature."""
    if gateway.lower() != "stripe":
        raise ValueError("only the stripe provider is supported")
    kind = kind.lower()
    if kind not in {"capture", "refund"}:
        raise ValueError("kind must be capture or refund")
    if not 1 <= amount_minor <= 99_999_999:
        raise ValueError("amount_minor must be between 1 and 99,999,999 USD cents")
    if not user_id.strip() or len(user_id) > 128 or any(ord(char) < 32 for char in user_id):
        raise ValueError("user_id must be 1–128 printable characters")

    now = int(time.time())
    event_id = f"evt_{uuid.uuid4().hex}"
    intent_id = payment_id or f"pi_{uuid.uuid4().hex[:24]}"

    if kind == "capture":
        event_type = "checkout.session.completed"
        obj = {
            "id": f"cs_test_{uuid.uuid4().hex[:14]}",
            "object": "checkout.session",
            "payment_intent": intent_id,
            "amount_total": amount_minor,
            "currency": "usd",
            "payment_status": "paid",
            "metadata": {"user_id": user_id},
        }
    else:
        event_type = "charge.refunded"
        obj = {
            "id": f"ch_{uuid.uuid4().hex[:24]}",
            "object": "charge",
            "payment_intent": intent_id,
            "amount": amount_minor,
            "amount_refunded": amount_minor,
            "currency": "usd",
            "refunded": True,
            "metadata": {"user_id": user_id},
        }

    payload = {
        "id": event_id,
        "object": "event",
        "api_version": "2024-06-20",
        "created": now,
        "data": {"object": obj},
        "livemode": False,
        "pending_webhooks": 1,
        "request": {"id": None, "idempotency_key": None},
        "type": event_type,
    }
    body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    headers = {"Content-Type": "application/json"}
    if secret:
        signed_payload = str(now).encode() + b"." + body
        signature = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()
        headers["Stripe-Signature"] = f"t={now},v1={signature}"

    direction = amount_minor if kind == "capture" else -amount_minor
    return WebhookEvent(event_id, event_type, intent_id, body, headers, amount_minor, direction)
