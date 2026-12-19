import httpx
import pytest
from retryfuzz.demo_app import create_app
from retryfuzz.payloads import build_event

@pytest.mark.asyncio
async def test_official_stripe_sdk_verifies_and_deduplicates(tmp_path):
    secret = "whsec_local_test_only"
    app = create_app(database=tmp_path / "demo.db", webhook_secret=secret)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        event = build_event("stripe", "capture", amount_minor=1250, secret=secret)
        first = await c.post("/webhooks/stripe", content=event.body, headers=event.headers)
        duplicate = await c.post("/webhooks/stripe", content=event.body, headers=event.headers)
        state = await c.get("/test-state/demo")
    assert first.status_code == duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert state.json() == {"balance": 1250, "ledger_count": 1}

@pytest.mark.asyncio
async def test_invalid_signature_rejected_without_mutation(tmp_path):
    secret = "whsec_local_test_only"
    app = create_app(database=tmp_path / "demo.db", webhook_secret=secret)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        event = build_event("stripe", "capture", secret="wrong_secret")
        response = await c.post("/webhooks/stripe", content=event.body, headers=event.headers)
        state = await c.get("/test-state/demo")
    assert response.status_code == 400
    assert state.json() == {"balance": 0, "ledger_count": 0}

@pytest.mark.asyncio
async def test_refund_records_negative_delta(tmp_path):
    secret = "whsec_local_test_only"
    app = create_app(database=tmp_path / "demo.db", webhook_secret=secret)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        capture = build_event("stripe", "capture", payment_id="pi_same", amount_minor=900, secret=secret)
        refund = build_event("stripe", "refund", payment_id="pi_same", amount_minor=900, secret=secret)
        await c.post("/webhooks/stripe", content=capture.body, headers=capture.headers)
        await c.post("/webhooks/stripe", content=refund.body, headers=refund.headers)
        state = await c.get("/test-state/demo")
    assert state.json() == {"balance": 0, "ledger_count": 2}

@pytest.mark.asyncio
async def test_lost_ack_after_commit_retry_is_noop(tmp_path):
    secret = "whsec_local_test_only"
    app = create_app(database=tmp_path / "demo.db", webhook_secret=secret, enable_test_faults=True)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        event = build_event("stripe", "capture", amount_minor=700, secret=secret)
        failed = await c.post("/webhooks/stripe", content=event.body, headers={**event.headers, "x-retryfuzz-fault": "after_commit"})
        retry = await c.post("/webhooks/stripe", content=event.body, headers=event.headers)
        state = await c.get("/test-state/demo")
    assert failed.status_code == 500 and retry.status_code == 200
    assert retry.json()["duplicate"] is True
    assert state.json() == {"balance": 700, "ledger_count": 1}

@pytest.mark.asyncio
async def test_precommit_failure_rolls_back_and_retry_succeeds(tmp_path):
    secret = "whsec_local_test_only"
    app = create_app(database=tmp_path / "demo.db", webhook_secret=secret, enable_test_faults=True)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
        event = build_event("stripe", "capture", amount_minor=800, secret=secret)
        failed = await c.post("/webhooks/stripe", content=event.body, headers={**event.headers, "x-retryfuzz-fault": "before_commit"})
        before = await c.get("/test-state/demo")
        retry = await c.post("/webhooks/stripe", content=event.body, headers=event.headers)
        after = await c.get("/test-state/demo")
    assert failed.status_code == 500
    assert before.json() == {"balance": 0, "ledger_count": 0}
    assert retry.status_code == 200
    assert after.json() == {"balance": 800, "ledger_count": 1}
