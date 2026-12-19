# Known limitations and safety notes

- **Alpha status:** CI and unit tests are not production certification. Run only in isolated local/staging environments you own or are authorized to test.
- **DNS rebinding:** hostname validation resolves addresses before the request, but the HTTP client resolves again when connecting. Use network egress controls or a dedicated network namespace for strong SSRF protection.
- **Host allowlist:** remote requests require an exact hostname allowlist and HTTPS. The allowlist does not replace network-layer egress controls.
- **Private-target opt-in:** --allow-private permits private/loopback addresses and HTTP for isolated local testing. Never use it against an untrusted network.
- **Stripe fixtures:** generated events are synthetic test-mode-shaped examples, not official Stripe fixture exports or a guarantee of full schema compatibility for every API version and destination.
- **Signature compatibility:** signature generation follows the timestamped HMAC-SHA256 construction. Confirm against Stripe's official SDK and your actual endpoint secret/API version in a test-mode integration.
- **Short-timeout retry:** a timeout does not establish whether the server committed; the scenario is best-effort repeated delivery with uncertain acknowledgement.
- **Out-of-order pair:** refund-before-capture is intentionally adversarial, is not a valid Stripe payment lifecycle, and is disabled by default.
- **State oracle:** exact before/after counters require a dedicated test account with no unrelated writes. Eventual consistency may require a longer settle period.
- **No live-mode safety guarantee:** the confirmation flag and host allowlist reduce accidental targeting but cannot prove that a hostname is a staging system. Never configure live payment endpoints.
- **No distributed scheduler:** campaigns run in one process and do not coordinate across workers.
