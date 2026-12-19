from __future__ import annotations

import time

import httpx

from .models import RequestRecord, WebhookEvent


class WebhookTransport:
    def __init__(self, client: httpx.AsyncClient, *, timeout: float):
        self.client = client
        self.timeout = timeout

    async def send(self, target: str, event: WebhookEvent, scenario: str, *, timeout: float | None = None) -> RequestRecord:
        started = time.perf_counter()
        try:
            response = await self.client.post(
                target,
                content=event.body,
                headers=event.headers,
                timeout=httpx.Timeout(timeout if timeout is not None else self.timeout),
                follow_redirects=False,
            )
            elapsed = (time.perf_counter() - started) * 1000
            status = response.status_code
            outcome = "accepted" if 200 <= status < 300 else "http_error"
            return RequestRecord(scenario, event.event_id, status, outcome, elapsed)
        except httpx.TimeoutException as exc:
            return RequestRecord(scenario, event.event_id, None, "timeout", (time.perf_counter() - started) * 1000, type(exc).__name__)
        except httpx.HTTPError as exc:
            return RequestRecord(scenario, event.event_id, None, "network_error", (time.perf_counter() - started) * 1000, type(exc).__name__)
