from __future__ import annotations
import time
import httpx
from .models import RequestRecord, WebhookEvent

class WebhookTransport:
    def __init__(self, client: httpx.AsyncClient, *, timeout: float):
        self.client, self.timeout = client, timeout
    async def send(self, target: str, event: WebhookEvent, scenario: str, *, timeout: float | None = None) -> RequestRecord:
        start = time.perf_counter()
        try:
            response = await self.client.post(target, content=event.body, headers=event.headers, timeout=timeout or self.timeout)
            code = response.status_code
            outcome = "accepted" if 200 <= code < 300 else "http_error"
            return RequestRecord(scenario, event.event_id, code, outcome, (time.perf_counter()-start)*1000)
        except httpx.TimeoutException as exc:
            return RequestRecord(scenario, event.event_id, None, "timeout", (time.perf_counter()-start)*1000, type(exc).__name__)
        except httpx.HTTPError as exc:
            return RequestRecord(scenario, event.event_id, None, "network_error", (time.perf_counter()-start)*1000, str(exc))
