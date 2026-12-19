# Known limitations

- Provider payloads are synthetic examples, not a guarantee of full/current Stripe or Razorpay schema conformance. Validate fixtures against provider documentation and your integration version.
- The short read timeout creates an ambiguous acknowledgement, not proof that the server committed before the retry.
- The current campaign focuses on concurrent duplicates and ambiguous-ack retries. It does not yet provide deterministic out-of-order delivery.
- State assertions require an application-specific endpoint and a dedicated test account. Concurrent unrelated writes can invalidate the measurement.
- The allow-private flag is an explicit opt-in, not a complete network sandbox. Run in an isolated environment and do not expose secrets in logs.
- This alpha version has no DNS/IP pinning, rate scheduler, distributed runner, or production authorization guard.
