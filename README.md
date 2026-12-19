# retryfuzz

**Local-first chaos testing for Stripe webhook reliability and idempotency.**

retryfuzz delivers controlled webhook duplicates and retries to a test endpoint you own. It is a test runner—not a payment processor, relay, or production monitoring service.

> **Use only against systems you own or are explicitly authorized to test.** Run against isolated local/staging infrastructure with disposable test data. Never use live payment credentials or real customer records.

## Scenarios

- **Concurrent duplicates:** N concurrent deliveries share one event ID and exact request body.
- **Short-timeout retry:** a short first-attempt timeout is followed by retries of the same event. The timeout is not guaranteed to occur; even when it does, it does not prove the server failed to commit.
- **Optional out-of-order pair:** an intentionally adversarial refund-before-capture sequence. It is not a valid Stripe payment lifecycle and is disabled by default.
- **State oracle:** before/after endpoint checks exact balance and ledger-count deltas. Without an oracle the result is INCONCLUSIVE, never PASS.

Generated payloads are synthetic Stripe test-mode-shaped fixtures. They are not certified complete fixtures for every Stripe API version or webhook endpoint configuration.

## Install

Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

Development:

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

## Quick start

Local test server:

```bash
export RETRYFUZZ_WEBHOOK_SECRET="whsec_your_test_endpoint_secret"
retryfuzz blast \
  --url http://127.0.0.1:8000/webhooks/stripe \
  --assert-url http://127.0.0.1:8000/test-state/retryfuzz-demo \
  --allow-private \
  --confirm-test-target \
  --concurrency 10
```

Remote staging endpoint (allowlist the exact hostname):

```bash
export RETRYFUZZ_WEBHOOK_SECRET="whsec_your_staging_endpoint_secret"
retryfuzz blast \
  --url https://staging.example.com/webhooks/stripe \
  --assert-url https://staging.example.com/test-state/retryfuzz-demo \
  --allowed-host staging.example.com \
  --confirm-test-target \
  --concurrency 10
```

Add `--json` for machine-readable output. Add `--include-out-of-order` only when your test handler is explicitly designed to exercise that invalid lifecycle sequence. Use `--retries 0` to disable extra retry deliveries.

## State oracle contract

The GET endpoint supplied with `--assert-url` must return:

```json
{"balance": 12500, "ledger_count": 7}
```

Both fields must be integers. Balance must be in the same minor units as `--amount`. The ledger count must be scoped to the dedicated test account and the events under test. Do not run unrelated writes against that account during a campaign.

The default campaign contains two logical capture events: one concurrent duplicate burst and one short-timeout/retry sequence. The expected balance delta is therefore twice `--amount`, and the expected ledger delta is two. The optional out-of-order pair adds one capture and one refund (net zero balance, two ledger rows) only if the application deliberately records both.

## Options

| Option | Default | Description |
|---|---:|---|
| `--url` | required | Webhook POST endpoint |
| `--assert-url` | none | State endpoint returning integer balance and ledger_count |
| `--allowed-host` | none | Exact remote hostname allowlist; repeat for multiple hosts |
| `--confirm-test-target` | off | Required acknowledgement before sending traffic |
| `--concurrency` | 10 | Concurrent duplicate attempts, 2–100 |
| `--amount` | 1000 | Amount in USD cents (Stripe minor units) |
| `--timeout` | 5.0 | HTTP request timeout in seconds |
| `--settle` | 1.0 | Wait before final state read |
| `--retries` | 2 | Additional deliveries after the first short-timeout attempt, 0–10 |
| `--user-id` | retryfuzz-demo | Test account metadata |
| `--allow-private` | off | Permit private/loopback targets and HTTP for isolated tests only |
| `--include-out-of-order` | off | Enable adversarial refund-before-capture sequence |
| `--json` | off | Emit JSON |

Set `RETRYFUZZ_WEBHOOK_SECRET` in the environment; the CLI intentionally has no secret argument so credentials are not exposed in process listings. Query strings in the reported target URL are redacted. Avoid putting credentials in URL paths. The generated `Stripe-Signature` header follows Stripe's timestamped HMAC-SHA256 format. Use a Stripe test-mode endpoint secret and validate fixtures against the API version configured for your endpoint.

## Target safety

Remote targets must use HTTPS and an exact `--allowed-host` entry. Hostnames are resolved and non-global addresses are rejected by default. Redirects and environment-configured HTTP proxies are disabled. `--allow-private` permits private/loopback addresses only and is intended for isolated local tests. `--confirm-test-target` is required before any requests are sent.

The hostname check is not a complete defense against DNS rebinding because the HTTP stack resolves the name again when connecting. For strict isolation, run inside a dedicated container/network namespace with outbound firewall rules allowing only the intended staging service. Do not expose this tool as an unauthenticated network service.

## Exit codes

- `0`: configured state invariants passed
- `1`: state invariant failed
- `2`: configuration or execution error
- `3`: inconclusive (no state oracle)

HTTP 2xx responses alone do not establish idempotency.

## Architecture

```text
CLI → target validation → campaign runner
                       ├─ scenario scheduler
                       ├─ synthetic Stripe event/signature builders
                       ├─ async HTTP transport
                       ├─ state oracle
                       └─ verdict/report model
```

See [architecture](docs/architecture.md), [scenario semantics](docs/scenarios.md), and [known limitations](docs/known-limitations.md).

## Development

```bash
git clone https://github.com/veracust-HQ/retryfuzz.git
cd retryfuzz
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

## Status

**Alpha software.** CI covers Python 3.10–3.12, unit tests, lint, and package installation. This does not constitute production certification. The tool still requires validation against a real Stripe test-mode integration and deployment-specific network egress controls.

## License

MIT.
