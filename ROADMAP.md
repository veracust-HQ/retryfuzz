# Roadmap

## 0.4.x
- [x] Modular runner, scenario, transport, assertion and report layers.
- [x] Concurrent duplicate and ambiguous acknowledgement scenarios.
- [x] Adversarial refund-before-capture sequence.
- [x] Exact balance and ledger delta assertions.
- [x] Non-public hostname/IP checks and no proxy/redirect following.
- [ ] DNS pinning and network-namespace test harness.
- [ ] Full integration tests against a deterministic reference webhook app.
- [ ] Provider fixtures validated against current official schemas and signature test vectors.

## 0.5.x
- [ ] Configurable scenario plans and pacing/rate limits.
- [ ] JUnit and HTML reports.
- [ ] Pluggable assertion adapters.
- [ ] Cancellation, graceful shutdown, and resumable campaign artifacts.

## Before a stable release
- [ ] Security review and SSRF threat-model review.
- [ ] Cross-platform CI and dependency audit.
- [ ] Reproducible package build and install tests.
- [ ] Verified Stripe/Razorpay test-mode integration suites.
