from __future__ import annotations

import asyncio
import os

import typer
from rich import print

from . import __version__
from .models import Verdict
from .report import render
from .runner import run_campaign
from .safety import SafetyError, validate_target

app = typer.Typer(no_args_is_help=True, help="Local-first chaos testing for Stripe webhook reliability.")


@app.command()
def blast(
    url: str = typer.Option(..., "--url", help="Stripe webhook POST endpoint."),
    assert_url: str | None = typer.Option(None, "--assert-url", help="GET endpoint returning integer balance and ledger_count."),
    allowed_host: list[str] = typer.Option([], "--allowed-host", help="Exact allowed hostname; repeat for each remote host."),
    confirm_test_target: bool = typer.Option(False, "--confirm-test-target", help="Required acknowledgement that this is an isolated test/staging target."),
    concurrency: int = typer.Option(10, min=2, max=100, help="Concurrent duplicate deliveries (2–100)."),
    amount: int = typer.Option(1000, min=1, max=99_999_999, help="Amount in Stripe minor units (USD cents in generated fixtures)."),
    timeout: float = typer.Option(5.0, min=0.1, max=60.0),
    settle: float = typer.Option(1.0, min=0.0, max=60.0, help="Wait before final state read."),
    retries: int = typer.Option(2, min=0, max=10, help="Additional deliveries after the short-timeout attempt."),
    user_id: str = typer.Option("retryfuzz-demo"),
    allow_private: bool = typer.Option(False, "--allow-private", help="Permit private/loopback HTTP targets for isolated local testing only."),
    include_out_of_order: bool = typer.Option(False, "--include-out-of-order", help="Also send an intentionally adversarial refund-before-capture pair."),
    json_output: bool = typer.Option(False, "--json", help="Emit machine-readable JSON."),
) -> None:
    """Run Stripe duplicate and short-timeout retry scenarios against an authorized test target."""
    if not confirm_test_target:
        raise typer.BadParameter("pass --confirm-test-target only after verifying this is an isolated test/staging endpoint")
    if not user_id.strip():
        raise typer.BadParameter("--user-id cannot be empty")
    # Secrets are environment-only: command-line arguments can be exposed in process listings.
    secret = os.environ.get("RETRYFUZZ_WEBHOOK_SECRET")
    if not secret:
        raise typer.BadParameter("set RETRYFUZZ_WEBHOOK_SECRET to a Stripe test-mode endpoint secret")
    try:
        target = validate_target(url, allowed_hosts=set(allowed_host), allow_private=allow_private)
        state_url = (
            validate_target(assert_url, allowed_hosts=set(allowed_host), allow_private=allow_private)
            if assert_url
            else None
        )
        report = asyncio.run(
            run_campaign(
                target=target,
                gateway="stripe",
                assert_url=state_url,
                concurrency=concurrency,
                amount_minor=amount,
                timeout=timeout,
                settle_seconds=settle,
                user_id=user_id,
                secret=secret,
                retry_count=retries,
                include_out_of_order=include_out_of_order,
            )
        )
    except (SafetyError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    except Exception as exc:
        # Avoid echoing exception text: HTTP libraries may include credential-bearing URLs.
        print(f"[red]Run error:[/red] {type(exc).__name__}")
        raise typer.Exit(2) from exc

    render(report, json_output=json_output)
    if report.invariant.verdict == Verdict.FAIL:
        raise typer.Exit(1)
    if report.invariant.verdict in {Verdict.INCONCLUSIVE, Verdict.ERROR}:
        raise typer.Exit(3 if report.invariant.verdict == Verdict.INCONCLUSIVE else 2)


@app.command()
def version() -> None:
    print(f"retryfuzz {__version__}")


if __name__ == "__main__":
    app()
