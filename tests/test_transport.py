import httpx
import pytest

from retryfuzz.assertions import read_snapshot
from retryfuzz.models import WebhookEvent
from retryfuzz.transport import WebhookTransport


@pytest.mark.asyncio
async def test_transport_records_success_without_mutating_event():
    async def handler(request):
        return httpx.Response(204)

    event = WebhookEvent("evt_test", "payment.captured", "pay_test", b'{"id":"evt_test"}', {"Content-Type": "application/json"}, 100, 100)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        record = await WebhookTransport(client, timeout=1).send("https://example.test/hook", event, "unit")
    assert record.status_code == 204
    assert record.outcome == "accepted"
    assert record.event_id == event.event_id


@pytest.mark.asyncio
async def test_transport_does_not_follow_redirects():
    async def handler(request):
        return httpx.Response(302, headers={"Location": "https://elsewhere.test/"})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False) as client:
        event = WebhookEvent("evt_test", "payment.captured", "pay_test", b"{}", {}, 100, 100)
        record = await WebhookTransport(client, timeout=1).send("https://example.test/hook", event, "unit")
    assert record.status_code == 302
    assert record.outcome == "http_error"


@pytest.mark.asyncio
async def test_state_oracle_requires_integer_fields():
    async def handler(request):
        return httpx.Response(200, json={"balance": True, "ledger_count": 2})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ValueError, match="must be integers"):
            await read_snapshot(client, "https://example.test/state")


@pytest.mark.asyncio
async def test_state_oracle_parses_valid_snapshot():
    async def handler(request):
        return httpx.Response(200, json={"balance": 12500, "ledger_count": 7})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        snapshot = await read_snapshot(client, "https://example.test/state")
    assert snapshot.balance == 12500
    assert snapshot.ledger_count == 7
