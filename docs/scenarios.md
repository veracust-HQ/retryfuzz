# Scenario semantics

## Concurrent duplicate

One logical capture event (one event ID and serialized body) is delivered concurrently N times. The state oracle expects one corresponding business effect and one ledger row.

## Short-timeout retry

One logical capture event is sent with a short first-attempt timeout, then retried with the same event ID and exact body bytes. The short timeout is a best-effort fault stimulus, not a deterministic guarantee: the request may complete before the timeout, and a client timeout never proves whether the server committed. Treat the scenario as repeated delivery with an uncertain acknowledgement.

## Out-of-order pair (opt-in)

A refund event is delivered before its corresponding capture event, using the same payment identifier but distinct event IDs. This is deliberately adversarial and is not a valid Stripe refund lifecycle. It is disabled by default. Enable only when the application test harness explicitly expects this invalid ordering. The expected net balance delta is zero and the oracle expects two ledger entries if the application records both events.

## State oracle

The optional assertion endpoint returns integer `balance` and `ledger_count`. The campaign compares exact deltas. Use a dedicated test account with no unrelated writes; eventual-consistency systems may require a longer settle interval. The default campaign has two logical capture events, so expected deltas are `2 * amount` and `2` ledger rows.
