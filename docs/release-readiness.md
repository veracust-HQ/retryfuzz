# Release-readiness checklist

A green unit-test and package-build workflow is necessary, but not sufficient, for a release.

## Automated checks

- [ ] CI passes on every supported Python version.
- [ ] Ruff and the complete test suite pass.
- [ ] The built wheel installs in a clean environment and the console entry point runs.
- [ ] Dependency update alerts are reviewed and resolved.
- [ ] The release notes describe behavior changes and known limitations.

## Stripe test-mode integration

- [ ] Use a dedicated Stripe test-mode account and a disposable application tenant.
- [ ] Configure a real Stripe test webhook endpoint and its test signing secret.
- [ ] Verify the endpoint's configured API version and supported event types.
- [ ] Verify signature validation using Stripe's SDK in the application.
- [ ] Verify deduplication is persisted by Stripe event ID, with a database uniqueness constraint or equivalent atomic operation.
- [ ] Run a duplicate burst and the short-timeout retry scenario.
- [ ] Confirm the state oracle is isolated from unrelated writes and reports exact balance and ledger deltas.
- [ ] Capture the resulting report and verify it contains no secrets or customer data.
- [ ] Exercise failure behavior: invalid signature, duplicate event, delayed response, endpoint 5xx, and unavailable state oracle.

## Network and operational controls

- [ ] Run in an isolated container or network namespace.
- [ ] Enforce outbound firewall rules for the exact staging service; do not rely on DNS validation alone.
- [ ] Ensure test data cannot reach live payment systems.
- [ ] Set conservative concurrency, amount, timeout, and retry limits.
- [ ] Keep webhook secrets in environment/secret-manager injection, never in command-line arguments or source control.
- [ ] Have an operator-approved rollback and incident contact.

## Release decision

Do not label a release production-ready until the Stripe test-mode integration and network-control checklists above have been completed and reviewed. The current event payloads are synthetic fixtures, not a guarantee of complete compatibility with every Stripe API version or application-specific webhook implementation.
