# Known limitations and safety notes

- **Alpha status:** this project is not production-certified. Run only in isolated local/staging environments you own or are authorized to test.
- **DNS rebinding:** target validation resolves hostnames and rejects non-global results, but the HTTP client resolves again when connecting. Use network egress controls or a dedicated network namespace for strong SSRF protection.
- **Private-target opt-in:** --allow-private disables the public-address check. It is only for isolated test environments.
- **Stripe fixtures:** generated events are synthetic test-mode-shaped examples, not a guarantee of full Stripe schema compatibility for every API version or event destination. Validate them against the exact Stripe API version and webhook endpoint configuration you use.
- **Ambiguous acknowledgement:** a client timeout does not establish whether the server committed. The retry tests idempotent handling of uncertain delivery.
- **Out-of-order pair:** refund-before-capture is intentionally adversarial and is not a valid Stripe payment lifecycle. Stripe does not promise that this sequence is a valid refund workflow; interpret the result as an application ordering stress test only.
- **State oracle:** exact before/after counters require a dedicated test account with no unrelated writes. Eventual consistency may require a longer settle period.
- **No production guard:** a user can still deliberately target a live endpoint. There is no allowlist, confirmation challenge, or rate-limit policy in this alpha CLI.
- **No distributed scheduler:** campaigns run in one process and do not coordinate across workers.
