# retryfuzz

**Local-first chaos testing for payment webhook reliability and idempotency.**

`retryfuzz` sends controlled duplicate and retry deliveries to a webhook endpoint so you can test whether your application safely handles at-least-once delivery. It is a developer test tool—not a payment processor, webhook relay, or production monitoring service.

> **Safety:** Run only against systems you own or are explicitly authorized to test. Start with local/staging and a disposable test account. The CLI caps concurrency, does not follow redirects, and requires `--allow-private` for loopback/plain-HTTP targets. Do not point it at live payment endpoints without a deliberate test plan.

## What it tests

- **Concurrent duplicate delivery:** sends the same event ID and payload concurrently to exercise deduplication under contention.
- **Ambiguous acknowledgement retry:** sends an event, uses a short client read timeout for the first attempt, then retries identical bytes and event ID. A timeout is ambiguous: the server may already have committed.
- **State assertions:** optionally reads before/after application state and checks exact balance and ledger deltas.
- **Reports:** terminal or JSON output, with explicit `PASS`, `FAIL`, or `INCONCLUSIVE` verdicts.

This alpha release does not claim deterministic out-of-order delivery or provider-certified schema compatibility. See [known limitations](docs/known-limitations.md).

## Install

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate                 # Windows: .venv\\Scripts\\Activate.ps1
python -m pip install -e .
```

Development dependencies:

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

## Quick start

For a local endpoint, explicitly opt in to private/HTTP targets:

```bash
export RETRYFUZZ_WEBHOOK_SECRET="your-test-secret"
retryfuzz blast \\
  --url http://127.0.0.1:8000/webhooks/payments \\
  --gateway stripe \\
  --assert-url http://127.0.0.1:8000/test-state/retryfuzz-demo \\
  --concurrency 10 \\
  --allow-private
```

For a remote staging endpoint, use HTTPS and omit `--allow-private`:

```bash
RETRYFUZZ_WEBHOOK_SECRET="your-staging-secret" retryfuzz blast \\
  --url https://staging.example.com/webhooks/stripe \\
  --gateway stripe \\
  --assert-url https://staging.example.com/test-state/retryfuzz-demo \\
  --concurrency 10
```

Machine-readable report:

```bash
retryfuzz blast --url https://staging.example.com/webhooks --gateway stripe --json
```

## Assertion contract

The optional `--assert-url` endpoint must respond to GET with JSON containing integer `balance` and `ledger_count` fields. Balance must use the same minor units as `--amount`; ledger_count should count rows relevant to this test user. Keep this endpoint read-only and use a dedicated test account.

retryfuzz snapshots state before and after the campaign. It expects exactly one balance effect and one ledger row per logical event, regardless of repeated deliveries. Without an assertion URL, the verdict is `INCONCLUSIVE`: HTTP 2xx responses alone do not prove idempotency.

## CLI options

| Option | Default | Meaning |
|---|---:|---|
| `--url` | required | Webhook POST endpoint |
| `--gateway` | `stripe` | Payload family: `stripe` or `razorpay` |
| `--assert-url` | none | State endpoint for invariant checks |
| `--concurrency` | `10` | Duplicate burst size, 2–100 |
| `--amount` | `1000` | Amount in provider minor units |
| `--timeout` | `5.0` | Request timeout, seconds |
| `--settle` | `0.5` | Wait before final state read |
| `--user-id` | `retryfuzz-demo` | Test account metadata |
| `--allow-private` | off | Permit loopback/plain HTTP for local tests |
| `--json` | off | Emit JSON report |

Set `RETRYFUZZ_WEBHOOK_SECRET` instead of passing secrets on the command line, where shell history or process listings may expose them.

## Exit codes

- `0`: no invariant failure (including an inconclusive run)
- `1`: configured invariant failed
- `2`: invalid configuration or execution error

## Architecture

```text
CLI → Safety validation → Campaign runner
                         ├─ Scenario scheduler
                         ├─ Payload/signature builders
                         ├─ Async HTTP transport
                         └─ State assertion adapter
                                  ↓
                           Rich / JSON report
```

Core modules are separated into payloads, scenarios, transport, assertions, runner, safety, and reporting. See [architecture](docs/architecture.md) and [scenario semantics](docs/scenarios.md).

## Development

```bash
git clone https://github.com/veracust-HQ/retryfuzz.git
cd retryfuzz
python -m pip install -e ".[dev]"
pytest -q
ruff check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Roadmap

1. Harden delivery scheduling and test coverage.
2. Add deterministic delayed/out-of-order scenario orchestration.
3. Add pluggable assertion adapters and provider fixture validation.
4. Add JUnit/HTML reporting and CI-friendly scenario profiles.
5. Explore team workflows only after validating repeat developer usage.

## License

MIT. See [LICENSE](LICENSE).
