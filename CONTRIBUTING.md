# Contributing

1. Open an issue describing the bug or proposed scenario.
2. Create a focused branch and add tests for behavior changes.
3. Run pytest -q and ruff check .
4. Keep scenario semantics explicit: distinguish delivery attempts from logical events.
5. Never include real payment data, credentials, or production endpoints in fixtures.

Provider payload changes should include fixture tests and links to the relevant provider documentation in the pull request.
