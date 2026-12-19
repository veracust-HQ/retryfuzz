# Known limitations and safety notes

- **Alpha status:** this project is not production-certified. Run only in isolated local/staging environments you own or are authorized to test.
- **DNS rebinding:** target validation resolves hostnames and rejects non-global results, but the HTTP client resolves again when connecting. Use network egress controls or a dedicated network namespace for strong SSRF protection.
- **Private-target opt-in:** --allow-private disables the public-address check. It is only for isolated test environments.
- **Provider fixtures:** payloads are synthetic examples, not a guarantee of full/current Stripe or Razorpay schema compatibility. Verify API versions and signatures against official provider docs and test vectors.
- **Ambiguous acknowledgement:** a client timeout does not establish whether the server committed. The retry tests idempotent handling of uncertain delivery.
- **Out-of-order pair:** refund-before-capture is an intentionally adversarial sequence, not a valid lifecycle. Some providers/apps may reject or defer the refund; interpret results accordingly.
- **State oracle:** exact before/after counters require a dedicated test account with no unrelated writes. Eventual consistency may require a longer settle period.
- **No production guard:** a user can still deliberately target a live endpoint. There is no allowlist, confirmation challenge, or rate-limit policy in this alpha CLI.
- **No distributed scheduler:** campaigns run in one process and do not coordinate across workers.
