from __future__ import annotations
import httpx
from .models import InvariantResult, StateSnapshot, Verdict

async def read_snapshot(client: httpx.AsyncClient, url: str) -> StateSnapshot:
    response = await client.get(url)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or "balance" not in data or "ledger_count" not in data:
        raise ValueError("assert endpoint must return integer balance and ledger_count")
    balance, ledger = data["balance"], data["ledger_count"]
    if isinstance(balance, bool) or not isinstance(balance, int) or isinstance(ledger, bool) or not isinstance(ledger, int):
        raise ValueError("balance and ledger_count must be integers")
    if ledger < 0: raise ValueError("ledger_count cannot be negative")
    return StateSnapshot(balance, ledger)

def compare_snapshots(before: StateSnapshot, after: StateSnapshot, expected_balance_delta: int, expected_ledger_delta: int) -> InvariantResult:
    bd, ld = after.balance-before.balance, after.ledger_count-before.ledger_count
    ok = bd == expected_balance_delta and ld == expected_ledger_delta
    return InvariantResult(Verdict.PASS if ok else Verdict.FAIL, "All configured state invariants matched." if ok else "Observed balance or ledger delta differs from the expected exactly-once result.", before, after, expected_balance_delta, bd, expected_ledger_delta, ld)
