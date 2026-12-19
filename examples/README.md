# Local isolated harness

See [the local integration guide](../docs/local-integration.md). From the repository root:

```bash
docker compose -f examples/compose.yaml --profile test up --build --abort-on-container-exit --exit-code-from runner
```

Disposable local environment only. Never expose it publicly or use live payment credentials.
