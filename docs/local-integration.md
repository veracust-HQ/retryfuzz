# Local Stripe integration harness

The disposable example receiver verifies raw webhook bodies with Stripe's official Python SDK and stores processed event IDs plus ledger entries in SQLite. Both writes occur in one transaction; the event ID is unique.

## Run unit and integration tests
```bash
python -m pip install -e ".[dev,demo]"
pytest -q
```

Coverage includes valid/invalid Stripe signatures, duplicate delivery, capture/refund ledger deltas, transaction rollback before commit, and a simulated lost acknowledgement after commit. The latter proves that retrying the same event ID does not add a second ledger entry.

## Run isolated Docker campaign
From the repository root:
```bash
docker compose -f examples/compose.yaml --profile test up --build --abort-on-container-exit --exit-code-from runner
```
The Compose network is `internal: true`: runner and demo can communicate without general outbound access. The database is in a named volume. Reset it with:
```bash
docker compose -f examples/compose.yaml down -v
```

The default signing secret is a local-only placeholder. Never use a live Stripe secret, publish the demo port, or put real payment data in this database.

## Fault injection
Fault headers are available only when tests explicitly create the app with `enable_test_faults=True`:
- `before_commit`: aborts and rolls back the DB transaction.
- `after_commit`: commits, then returns HTTP 500 to simulate a lost acknowledgement.
- `delay`: delays the response for timeout tests.

## Remaining release gates
This is a sample integration harness, not proof about your application or production deployment. Validate actual Stripe event types, API version, database constraints, and state oracle against a real Stripe test-mode integration before calling the product production-ready. DNS rebinding and container/host network isolation also require deployment-level review. The demo's state endpoint is unauthenticated and must remain on the isolated local network.
