from __future__ import annotations
from collections import Counter
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from .models import RunReport

def render(report: RunReport, *, json_output: bool = False) -> None:
    if json_output:
        import json
        print(json.dumps(report.to_dict(), indent=2))
        return
    console = Console()
    table = Table(title="Request summary")
    for col in ("Scenario", "Count", "Outcomes"): table.add_column(col)
    groups = {}
    for record in report.records: groups.setdefault(record.scenario, []).append(record)
    for name, items in groups.items():
        counts = Counter(item.outcome for item in items)
        table.add_row(name, str(len(items)), ", ".join(f"{key}: {value}" for key, value in counts.items()))
    console.print(Panel(f"[bold]retryfuzz[/bold] · {report.gateway} · {report.target}"))
    console.print(table)
    inv = report.invariant
    color = {"PASS": "green", "FAIL": "red", "INCONCLUSIVE": "yellow", "ERROR": "red"}[inv.verdict.value]
    console.print(Panel(f"[{color}]{inv.verdict.value}[/{color}] — {inv.detail}"))
    if inv.before and inv.after:
        console.print(f"Balance delta: {inv.actual_balance_delta} / expected {inv.expected_balance_delta}; ledger delta: {inv.actual_ledger_delta} / expected {inv.expected_ledger_delta}")
