from __future__ import annotations

import asyncio

import typer
from rich import print

from . import __version__
from .models import Verdict
from .report import render
from .runner import run_campaign
from .safety import SafetyError, validate_target

app = typer.Typer(no_args_is_help=True, help="Local-first chaos testing for payment webhook reliability.")


@app.command()
def blast(
    url: str = typer.Option(..., "--url", help="Webhook POST endpoint."),
    gateway: str = typer.Option("stripe", "--gateway", help="Payload family: stripe or razorpay."),
    assert_url: str | None = typer.Option(None, "--assert-url", help="GET endpoint returning integer balance and ledger_count."),
    concurrency: int = typer.Option(10, min=2, max=100, help="Concurrent duplicate deliveries (2–100)."),
    amount: int = typer.Option(1000, min=1, help="Amount in provider minor units."),
    timeout: float = typer.Option(5.0, min=0.1, max=60.0),
    settle: float = typer.Option(1.0, min=0.0, max=60.0, help="Wait before final state read."),
    user_id: str = typer.Option("retryfuzz-demo"),
    secret: str | None = typer.Option(None, envvar="RETRYFUZZ_WEBHOOK_SECRET", help="Signing secret; prefer environment variable."),
    allow_private: bool = typer.Option(False, "--allow-private", help="Permit private/local HTTP targets for isolated tests."),
    no_out_of_order: bool = typer.Option(False, "--no-out-of-order", help="Disable refund-before-capture scenario."),
    json_output: bool = typer.Option(False, "--json", help="Emit machine-readable JSON."),
) -> None:
    """Run duplicate, retry, and out-of-order webhook scenarios."""
    gw = gateway.lower().strip()
    if gw not in {"stripe", "razorpay"}:
        raise typer.BadParameter("gateway must be stripe or razorpay")
    if not user_id.strip():
        raise typer.BadParameter("--user-id cannot be empty")
    try:
        target = validate_target(url, allow_private=allow_private)
        state_url = validate_target(assert_url, allow_private=allow_private) if assert_url else None
        report = asyncio.run(run_campaign(
            target=target, gateway=gw, assert_url=state_url, concurrency=concurrency,
            amount_minor=amount, timeout=timeout, settle_seconds=settle, user_id=user_id,
            secret=secret, include_out_of_order=not no_out_of_order,
        ))
    except (SafetyError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    except Exception as exc:
        print(f"[red]Run error:[/red] {type(exc).__name__}: {exc}")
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
