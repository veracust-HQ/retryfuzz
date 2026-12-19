# Changelog

## 0.4.0 — scenario and safety hardening

- Added refund-before-capture adversarial ordering scenario.
- Added hostname resolution checks for non-public addresses.
- Disabled environment proxy inheritance and HTTP redirects.
- Made inconclusive runs return a distinct non-zero exit code.
- Added target validation and invariant mismatch tests.
- Improved request timeout handling and error summaries.

This remains an alpha release; see docs/known-limitations.md.

## Unreleased — Stripe-only integration

- Narrowed the CLI and event builder to Stripe; removed the provider selector.
- Generate Stripe-style Checkout Session and Charge refund events with timestamped webhook signatures.
- Use Stripe PaymentIntent-shaped IDs in generated event relationships.
- Document Stripe fixture and lifecycle limitations explicitly.
