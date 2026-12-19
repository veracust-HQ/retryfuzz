# Architecture

retryfuzz is a single-process asynchronous campaign runner.

1. **CLI** validates user inputs and maps verdicts to stable process exit codes.
2. **Safety policy** validates URL structure and rejects hostnames resolving to non-global addresses by default.
3. **Scenario layer** creates logical events and delivery sequences. Duplicate attempts share event IDs and exact body bytes.
4. **Payload layer** creates synthetic provider-shaped event examples and optional HMAC signatures.
5. **Transport** sends requests asynchronously, disables redirects, and records HTTP outcomes, timeouts, and network errors.
6. **State oracle** reads application-owned state and compares exact balance and ledger-count deltas.
7. **Report model** emits terminal or JSON output.

The application under test owns persistence and business semantics. retryfuzz cannot prove idempotency from HTTP status codes; a state oracle is required for a PASS verdict.

## Network trust boundary

URL checks are defense in depth, not a complete SSRF sandbox. Hostname resolution can change between validation and connection. For strict isolation, run in a container/network namespace with outbound firewall rules restricting egress to the intended staging service.
