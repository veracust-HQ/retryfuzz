# Scenario semantics

## Concurrent duplicate

One logical event (one event ID and one serialized body) is delivered concurrently N times. The expected application effect is one balance mutation and one ledger row.

## Ambiguous acknowledgement retry

One logical event is delivered with a deliberately short first-attempt read timeout and then retried with the same event ID and bytes. A timeout means the client did not receive a response in time; it does not mean the server rolled back. The expected application effect remains exactly once.

## State oracle

The optional assertion endpoint returns integer balance and ledger_count. For each logical event, the test expects one corresponding balance effect and one ledger row. Do not share the test account with unrelated traffic during a run.
