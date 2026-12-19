from __future__ import annotations

import asyncio
import uuid

from .payloads import build_event
from .transport import WebhookTransport


async def concurrent_duplicate(transport: WebhookTransport, target: str, gateway: str, *, concurrency: int, user_id: str, amount_minor: int, secret: str | None):
    event = build_event(gateway, "capture", user_id=user_id, amount_minor=amount_minor, secret=secret)
    records = await asyncio.gather(*(transport.send(target, event, "concurrent-duplicate") for _ in range(concurrency)))
    return list(records), [event]


async def retry_after_timeout(transport: WebhookTransport, target: str, gateway: str, *, user_id: str, amount_minor: int, secret: str | None, retry_count: int):
    event = build_event(gateway, "capture", user_id=user_id, amount_minor=amount_minor, secret=secret)
    # A read timeout is ambiguous: the server may have committed the event.
    records = [await transport.send(target, event, "short-timeout-retry", timeout=0.05)]
    for _ in range(retry_count):
        records.append(await transport.send(target, event, "short-timeout-retry"))
    return records, [event]


async def out_of_order_pair(transport: WebhookTransport, target: str, gateway: str, *, user_id: str, amount_minor: int, secret: str | None):
    payment_id = f"pi_{uuid.uuid4().hex[:24]}"
    capture = build_event(gateway, "capture", payment_id=payment_id, user_id=user_id, amount_minor=amount_minor, secret=secret)
    refund = build_event(gateway, "refund", payment_id=payment_id, user_id=user_id, amount_minor=amount_minor, secret=secret)
    # Deliberately deliver refund before capture; this is adversarial, not a valid Stripe lifecycle.
    first = await transport.send(target, refund, "out-of-order-refund-first")
    second = await transport.send(target, capture, "out-of-order-capture-second")
    return [first, second], [capture, refund]
