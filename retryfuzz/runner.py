from __future__ import annotations

import asyncio

import httpx

from .assertions import compare_snapshots, read_snapshot
from .models import InvariantResult, RunReport, Verdict
from .scenarios import concurrent_duplicate, out_of_order_pair, retry_after_timeout
from .safety import redact_target
from .transport import WebhookTransport


async def run_campaign(
    *,
    target: str,
    gateway: str,
    assert_url: str | None,
    concurrency: int,
    amount_minor: int,
    timeout: float,
    settle_seconds: float,
    user_id: str,
    secret: str | None,
    retry_count: int = 2,
    include_out_of_order: bool = False,
) -> RunReport:
    if not 2 <= concurrency <= 100:
        raise ValueError("concurrency must be between 2 and 100")
    if not 1 <= amount_minor <= 99_999_999:
        raise ValueError("amount_minor must be between 1 and 99,999,999 USD cents")
    if timeout <= 0 or settle_seconds < 0:
        raise ValueError("timeout must be positive and settle_seconds cannot be negative")
    if not 0 <= retry_count <= 10:
        raise ValueError("retry_count must be between 0 and 10")
    if not user_id.strip() or len(user_id) > 128 or any(ord(char) < 32 for char in user_id):
        raise ValueError("user_id must be 1–128 printable characters")

    limits = httpx.Limits(
        max_connections=concurrency + retry_count + 5,
        max_keepalive_connections=concurrency + retry_count + 5,
    )
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(timeout),
        limits=limits,
        follow_redirects=False,
        trust_env=False,
    ) as client:
        transport = WebhookTransport(client, timeout=timeout)
        before = await read_snapshot(client, assert_url) if assert_url else None

        duplicate_records, duplicate_events = await concurrent_duplicate(
            transport,
            target,
            gateway,
            concurrency=concurrency,
            user_id=user_id,
            amount_minor=amount_minor,
            secret=secret,
        )
        retry_records, retry_events = await retry_after_timeout(
            transport,
            target,
            gateway,
            user_id=user_id,
            amount_minor=amount_minor,
            secret=secret,
            retry_count=retry_count,
        )
        records = duplicate_records + retry_records
        logical_events = duplicate_events + retry_events

        if include_out_of_order:
            order_records, order_events = await out_of_order_pair(
                transport,
                target,
                gateway,
                user_id=user_id,
                amount_minor=amount_minor,
                secret=secret,
            )
            records.extend(order_records)
            logical_events.extend(order_events)

        if before is None:
            invariant = InvariantResult(
                Verdict.INCONCLUSIVE,
                "No --assert-url supplied; HTTP responses alone cannot prove idempotency.",
            )
        else:
            await asyncio.sleep(settle_seconds)
            after = await read_snapshot(client, assert_url)
            expected_balance = sum(event.direction for event in logical_events)
            invariant = compare_snapshots(
                before,
                after,
                expected_balance,
                len(logical_events),
            )

        return RunReport(redact_target(target), gateway, records, invariant)
