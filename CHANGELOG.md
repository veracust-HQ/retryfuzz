# Changelog

## 0.3.0 — architecture refresh

- Split campaign execution into focused modules.
- Added explicit PASS/FAIL/INCONCLUSIVE/ERROR verdict model.
- Tightened state oracle to require exact balance and ledger deltas.
- Added bounded concurrency and opt-in for loopback/plain HTTP targets.
- Added signing secret support via RETRYFUZZ_WEBHOOK_SECRET.
- Documented ambiguous-ack semantics and known limitations.
