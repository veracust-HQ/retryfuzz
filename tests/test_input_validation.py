import pytest

from retryfuzz.payloads import build_event
from retryfuzz.runner import run_campaign


@pytest.mark.parametrize("amount", [0, -1, 100_000_000])
def test_payload_rejects_out_of_range_amount(amount):
    with pytest.raises(ValueError, match="amount_minor"):
        build_event("stripe", "capture", amount_minor=amount, secret="whsec_test")


@pytest.mark.parametrize("user_id", ["", "   ", "x" * 129, "bad\nvalue"])
def test_payload_rejects_invalid_user_id(user_id):
    with pytest.raises(ValueError, match="user_id"):
        build_event("stripe", "capture", user_id=user_id, secret="whsec_test")


@pytest.mark.asyncio
async def test_runner_rejects_invalid_amount_before_network_access():
    with pytest.raises(ValueError, match="amount_minor"):
        await run_campaign(
            target="https://example.test/hook",
            gateway="stripe",
            assert_url=None,
            concurrency=2,
            amount_minor=100_000_000,
            timeout=1,
            settle_seconds=0,
            user_id="test",
            secret="whsec_test",
        )


@pytest.mark.asyncio
async def test_runner_rejects_invalid_user_id_before_network_access():
    with pytest.raises(ValueError, match="user_id"):
        await run_campaign(
            target="https://example.test/hook",
            gateway="stripe",
            assert_url=None,
            concurrency=2,
            amount_minor=100,
            timeout=1,
            settle_seconds=0,
            user_id="bad\nvalue",
            secret="whsec_test",
        )
