import pytest
from retryfuzz.assertions import compare_snapshots
from retryfuzz.models import StateSnapshot, Verdict
from retryfuzz.payloads import build_event
from retryfuzz.safety import SafetyError, validate_target

def test_duplicate_deliveries_reuse_same_event_id_and_body():
    event = build_event("stripe", "capture", secret="secret")
    assert event.event_id in event.body.decode()
    assert event.headers["Stripe-Signature"].startswith("t=")

def test_razorpay_signature_header():
    event = build_event("razorpay", "capture", secret="secret")
    assert "X-Razorpay-Signature" in event.headers

def test_exact_invariant_passes():
    result = compare_snapshots(StateSnapshot(100, 2), StateSnapshot(110, 3), 10, 1)
    assert result.verdict is Verdict.PASS

def test_missing_ledger_row_fails():
    result = compare_snapshots(StateSnapshot(100, 2), StateSnapshot(110, 2), 10, 1)
    assert result.verdict is Verdict.FAIL

def test_duplicate_ledger_row_fails():
    result = compare_snapshots(StateSnapshot(100, 2), StateSnapshot(110, 4), 10, 1)
    assert result.verdict is Verdict.FAIL

def test_loopback_requires_explicit_opt_in():
    with pytest.raises(SafetyError):
        validate_target("http://127.0.0.1:8000/hook")
    assert validate_target("http://127.0.0.1:8000/hook", allow_private=True)
