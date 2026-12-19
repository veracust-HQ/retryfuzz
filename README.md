# retryfuzz

**Local-first chaos testing for Stripe webhook reliability and idempotency.**

retryfuzz delivers controlled webhook duplicates, ambiguous-ack retries, and out-of-order event pairs to an endpoint you own. It is a test runner—not a payment processor, relay, or production monitoring service.

> **Use only against systems you own or are explicitly authorized to test.** Start with an isolated local/staging environment and disposable test data. Never use live payment credentials or real customer records.

## Scenarios

- **Concurrent duplicates:** N concurrent deliveries share one event ID and exact request body.
- **Ambiguous acknowledgement:** a short client timeout is followed by retries of the same event. A timeout does not prove the server failed to commit.
- **Out-of-order pair:** a refund event is delivered before its corresponding capture event to expose ordering assumptions. This is intentionally adversarial, not a valid payment lifecycle.
- **State oracle:** optional before/after endpoint checks exact balance and ledger-count deltas. Without an oracle the result is INCONCLUSIVE, never PASS.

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

For a local test server:

```bash
export RETRYFUZZ_WEBHOOK_SECRET="test-secret"
retryfuzz blast \
  --url http://127.0.0.1:8000/webhooks/payments \
  --assert-url http://127.0.0.1:8000/test-state/retryfuzz-demo \
  --gateway stripe \
  --concurrency 10 \
  --allow-private
```

For a remote staging endpoint, use HTTPS:

```bash
RETRYFUZZ_WEBHOOK_SECRET="staging-secret" retryfuzz blast \
  --url https://staging.example.com/webhooks/stripe \
  --assert-url https://staging.example.com/test-state/retryfuzz-demo \
  --gateway stripe \
  --concurrency 10
```

Add `--json` for machine-readable output. Add `--no-out-of-order` to skip the adversarial refund-before-capture pair.

## State oracle contract

The GET endpoint supplied with `--assert-url` must return:

```json
{"balance": 12500, "ledger_count": 7}
```

Both fields must be integers. Balance must be in the same minor units as `--amount`. The ledger count must be scoped to the dedicated test account and the events under test. Do not run unrelated writes against that account during a campaign.

The campaign expects one balance effect and one ledger row per logical event. The duplicate burst and retry attempts each represent one logical capture; the ordering scenario contains one capture and one refund, so its net balance effect is zero and it contributes two ledger rows. Adapt the oracle/account setup to the semantics of your application before using this test.

## Options

| Option | Default | Description |
|---|---:|---|
| `--url` | required | Webhook POST endpoint |
| `--assert-url` | none | State endpoint returning integer balance and ledger_count |
| `--gateway` | stripe | Synthetic Stripe synthetic event payloads |
| `--concurrency` | 10 | Concurrent duplicate attempts, 2–100 |
| `--amount` | 1000 | Amount in provider minor units |
| `--timeout` | 5.0 | HTTP request timeout in seconds |
| `--settle` | 1.0 | Wait before final state read |
| `--user-id` | retryfuzz-demo | Test account metadata |
| `--allow-private` | off | Permit private/local targets and HTTP |
| `--no-out-of-order` | off | Disable refund-before-capture stress sequence |
| `--json` | off | Emit JSON |

Set `RETRYFUZZ_WEBHOOK_SECRET` rather than putting secrets in command-line arguments. The generated `Stripe-Signature` header follows Stripe's timestamped HMAC-SHA256 format. Use a Stripe test-mode endpoint secret and validate fixtures against the API version configured for your endpoint.

## Target safety

By default retryfuzz requires HTTPS and resolves target hostnames, rejecting non-global IP addresses. Redirects and environment-configured HTTP proxies are disabled. `--allow-private` is intended only for isolated local testing; it disables the public-address restriction. DNS is resolved again by the HTTP stack at connection time, so this hostname pre-check is not a complete defense against DNS rebinding. For higher assurance, run in a dedicated network namespace/container with outbound firewall rules allowing only your staging host.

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
                       ├─ synthetic event/signature builders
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

**Alpha software.** This release adds a deterministic ordering *sequence* (refund request is sent before capture request), but does not guarantee provider event-time semantics or model a valid refund lifecycle. It is not yet production-certified. Review the limitations and run it only in an isolated environment.

## License

MIT.
