from __future__ import annotations
import hashlib, hmac, json, time, uuid
from .models import WebhookEvent

def build_event(gateway: str, kind: str, *, payment_id: str | None = None, user_id: str = "retryfuzz-demo", amount_minor: int = 1000, secret: str | None = None) -> WebhookEvent:
    gateway, kind = gateway.lower(), kind.lower()
    if gateway not in {"stripe", "razorpay"}: raise ValueError("gateway must be stripe or razorpay")
    if kind not in {"capture", "refund"}: raise ValueError("kind must be capture or refund")
    if amount_minor <= 0: raise ValueError("amount_minor must be positive")
    now, eid = int(time.time()), f"evt_{uuid.uuid4().hex}"
    pid = payment_id or f"pay_{uuid.uuid4().hex[:16]}"
    if gateway == "stripe":
        typ = "checkout.session.completed" if kind == "capture" else "charge.refunded"
        obj = ({"id": f"cs_{uuid.uuid4().hex[:12]}", "object": "checkout.session", "payment_intent": pid, "amount_total": amount_minor, "currency": "usd", "payment_status": "paid", "metadata": {"user_id": user_id}} if kind == "capture" else {"id": f"ch_{uuid.uuid4().hex[:12]}", "object": "charge", "payment_intent": pid, "amount": amount_minor, "amount_refunded": amount_minor, "currency": "usd", "refunded": True, "metadata": {"user_id": user_id}})
        payload = {"id": eid, "object": "event", "type": typ, "created": now, "data": {"object": obj}}
    else:
        typ = "payment.captured" if kind == "capture" else "refund.created"
        entity = ({"id": pid, "entity": "payment", "amount": amount_minor, "currency": "INR", "status": "captured", "notes": {"user_id": user_id}} if kind == "capture" else {"id": f"rfnd_{uuid.uuid4().hex[:12]}", "entity": "refund", "amount": amount_minor, "currency": "INR", "payment_id": pid, "status": "processed", "notes": {"user_id": user_id}})
        key = "payment" if kind == "capture" else "refund"
        payload = {"entity": "event", "account_id": "acc_retryfuzz_demo", "event": typ, "contains": [key], "payload": {key: {"entity": entity}}, "created_at": now}
    body = json.dumps(payload, separators=(",", ":")).encode()
    headers = {"Content-Type": "application/json"}
    if gateway == "stripe":
        if secret:
            signed = f"{now}.".encode() + body
            sig = hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()
            headers["Stripe-Signature"] = f"t={now},v1={sig}"
    else:
        headers["X-Razorpay-Event-Id"] = eid
        if secret: headers["X-Razorpay-Signature"] = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return WebhookEvent(eid, typ, pid, body, headers, amount_minor, amount_minor if kind == "capture" else -amount_minor)
