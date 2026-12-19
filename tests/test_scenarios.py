import httpx
import pytest

from retryfuzz.scenarios import retry_after_timeout
from retryfuzz.transport import WebhookTransport


@pytest.mark.asyncio
async def test_retry_sequence_reuses_identical_event_body_and_signature():
    requests = []

    async def handler(request):
        requests.append((request.content, request.headers.get("Stripe-Signature")))
        return httpx.Response(200)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        records, events = await retry_after_timeout(
            WebhookTransport(client, timeout=1),
            "https://example.test/hook",
            "stripe",
            user_id="test-user",
            amount_minor=100,
            secret="whsec_test",
            retry_count=2,
        )

    assert len(records) == 3
    assert len(events) == 1
    assert len({body for body, _ in requests}) == 1
    assert len({signature for _, signature in requests}) == 1
    assert {record.event_id for record in records} == {events[0].event_id}
    assert {record.scenario for record in records} == {"short-timeout-retry"}
