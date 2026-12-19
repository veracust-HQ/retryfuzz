# Scenario semantics

## Concurrent duplicate

One logical capture event (one event ID and serialized body) is delivered concurrently N times. The state oracle expects one corresponding business effect and one ledger row.

## Ambiguous acknowledgement retry

One logical capture event is sent with a short first-attempt read timeout, then retried with the same event ID and bytes. A timeout only means the client did not receive a response in time; the server may have committed. The expected application effect is exactly once.

## Out-of-order pair

A refund event is delivered before its corresponding capture event, using the same payment identifier but distinct event IDs. This is deliberately adversarial and may not represent a valid provider lifecycle. The expected net balance delta is zero and the oracle expects two ledger entries if the application records both events.

## State oracle

The optional assertion endpoint returns integer `balance` and `ledger_count`. The campaign compares exact deltas. Use a dedicated test account with no unrelated writes; eventual-consistency systems may require a longer settle interval.
