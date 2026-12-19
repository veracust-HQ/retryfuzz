from __future__ import annotations
import asyncio
import httpx
from .assertions import compare_snapshots, read_snapshot
from .models import InvariantResult, RunReport, Verdict
from .scenarios import concurrent_duplicate, retry_after_timeout
from .transport import WebhookTransport

async def run_campaign(*, target: str, gateway: str, assert_url: str | None, concurrency: int, amount_minor: int, timeout: float, settle_seconds: float, user_id: str, secret: str | None, retry_count: int = 2) -> RunReport:
    limits = httpx.Limits(max_connections=concurrency+5, max_keepalive_connections=concurrency+5)
    async with httpx.AsyncClient(timeout=timeout, limits=limits, follow_redirects=False) as client:
        transport = WebhookTransport(client, timeout=timeout)
        before = await read_snapshot(client, assert_url) if assert_url else None
        dup_records, dup_events = await concurrent_duplicate(transport, target, gateway, concurrency=concurrency, user_id=user_id, amount_minor=amount_minor, secret=secret)
        retry_records, retry_events = await retry_after_timeout(transport, target, gateway, user_id=user_id, amount_minor=amount_minor, secret=secret, retry_count=retry_count)
        records = dup_records + retry_records
        if not assert_url or before is None:
            invariant = InvariantResult(Verdict.INCONCLUSIVE, "No --assert-url supplied; HTTP responses alone cannot prove idempotency.")
        else:
            await asyncio.sleep(settle_seconds)
            after = await read_snapshot(client, assert_url)
            logical_events = dup_events + retry_events
            invariant = compare_snapshots(before, after, sum(e.direction for e in logical_events), len(logical_events))
        return RunReport(target, gateway, records, invariant)
