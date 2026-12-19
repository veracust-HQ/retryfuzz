import hashlib
import hmac
import json

import pytest
import stripe

from retryfuzz.payloads import build_event


def test_stripe_event_has_expected_envelope_and_signature():
    secret = "whsec_test_secret"
    event = build_event("stripe", "capture", amount_minor=1250, secret=secret)

    payload = json.loads(event.body)
    assert payload["object"] == "event"
    assert payload["type"] == "checkout.session.completed"
    assert payload["livemode"] is False
    assert payload["data"]["object"]["object"] == "checkout.session"
    assert payload["data"]["object"]["payment_intent"].startswith("pi_")

    timestamp, signature = event.headers["Stripe-Signature"].split(",")
    timestamp = timestamp.removeprefix("t=")
    signature = signature.removeprefix("v1=")
    expected = hmac.new(
        secret.encode(), timestamp.encode() + b"." + event.body, hashlib.sha256
    ).hexdigest()
    assert hmac.compare_digest(signature, expected)


def test_generated_signature_is_accepted_by_official_stripe_sdk():
    secret = "whsec_retryfuzz_test_secret"
    event = build_event("stripe", "capture", secret=secret)

    verified = stripe.Webhook.construct_event(
        event.body,
        event.headers["Stripe-Signature"],
        secret,
    )

    assert verified["id"] == event.event_id
    assert verified["type"] == "checkout.session.completed"


def test_refund_event_uses_same_payment_intent_when_supplied():
    event = build_event("stripe", "refund", payment_id="pi_fixture123", amount_minor=700)
    payload = json.loads(event.body)

    assert payload["type"] == "charge.refunded"
    assert payload["data"]["object"]["object"] == "charge"
    assert payload["data"]["object"]["payment_intent"] == "pi_fixture123"
    assert event.direction == -700


def test_non_stripe_provider_is_rejected():
    with pytest.raises(ValueError, match="only the stripe provider is supported"):
        build_event("razorpay", "capture")
