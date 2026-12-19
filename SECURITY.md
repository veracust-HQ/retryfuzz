# Security Policy

## Supported versions

Security fixes are developed against the latest code on the default branch. Older releases may not receive security updates.

## Reporting a vulnerability

Please do not report exploitable vulnerabilities in public issues. Use GitHub's private vulnerability reporting for this repository (Security → Advisories → Report a vulnerability). Include the affected version or commit, impact, reproduction steps, and any relevant logs with secrets removed.

Do not include live payment credentials, webhook signing secrets, customer data, or production endpoint URLs in a report.

## Safe operation

retryfuzz sends synthetic Stripe-shaped webhook requests to a configured endpoint. Run it only against systems you own or are explicitly authorized to test, with disposable Stripe test-mode data. Keep it inside a network boundary that restricts outbound traffic to the intended test service. Hostname validation is not a substitute for network-level egress controls.
