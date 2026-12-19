import pytest

from retryfuzz.safety import SafetyError, validate_target


def test_remote_target_requires_exact_host_allowlist():
    with pytest.raises(SafetyError, match="--allowed-host"):
        validate_target("https://8.8.8.8/hook")
    assert validate_target(
        "https://8.8.8.8/hook", allowed_hosts={"8.8.8.8"}
    ) == "https://8.8.8.8/hook"


def test_private_target_requires_local_opt_in():
    with pytest.raises(SafetyError):
        validate_target("http://127.0.0.1:8000/hook")
    assert validate_target(
        "http://127.0.0.1:8000/hook", allow_private=True
    ) == "http://127.0.0.1:8000/hook"


def test_private_opt_in_does_not_allow_public_hosts():
    with pytest.raises(SafetyError, match="restricted to private/loopback"):
        validate_target("https://8.8.8.8/hook", allow_private=True)


def test_remote_http_is_rejected():
    with pytest.raises(SafetyError, match="Plain HTTP"):
        validate_target("http://8.8.8.8/hook", allowed_hosts={"8.8.8.8"})


def test_report_target_redacts_query_string_values():
    from retryfuzz.safety import redact_target

    assert redact_target("https://example.test/hook?token=secret&tenant=demo") == (
        "https://example.test/hook?REDACTED"
    )
    assert redact_target("https://example.test/hook") == "https://example.test/hook"
