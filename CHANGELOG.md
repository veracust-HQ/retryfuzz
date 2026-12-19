# Changelog

## 0.4.0 — scenario and safety hardening

- Added refund-before-capture adversarial ordering scenario.
- Added hostname resolution checks for non-public addresses.
- Disabled environment proxy inheritance and HTTP redirects.
- Made inconclusive runs return a distinct non-zero exit code.
- Added target validation and invariant mismatch tests.
- Improved request timeout handling and error summaries.

This remains an alpha release; see docs/known-limitations.md.
