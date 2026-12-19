# Architecture

retryfuzz is a local-first, single-process test runner.

- CLI module parses configuration and maps verdicts to exit codes.
- Safety module validates schemes, credentials, and local-target opt-in.
- Payload module builds provider-shaped synthetic events and optional signatures.
- Scenario module defines logical events and delivery patterns. Retries reuse the same event ID and bytes.
- Transport module performs asynchronous HTTP requests and records status, latency, and transport failures.
- Assertion module reads application-owned state and compares exact expected deltas.
- Runner orchestrates the campaign and produces a report model.
- Report module renders terminal or JSON output.

The application under test owns business logic and persistence. retryfuzz does not infer correctness from HTTP status codes; only an explicit state assertion can produce a PASS verdict.
