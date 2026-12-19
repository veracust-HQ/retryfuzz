from __future__ import annotations
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any

class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    INCONCLUSIVE = "INCONCLUSIVE"
    ERROR = "ERROR"

@dataclass(slots=True)
class WebhookEvent:
    event_id: str
    event_type: str
    payment_id: str
    body: bytes
    headers: dict[str, str]
    amount_minor: int
    direction: int

@dataclass(slots=True)
class RequestRecord:
    scenario: str
    event_id: str
    status_code: int | None
    outcome: str
    latency_ms: float
    error: str | None = None

@dataclass(slots=True)
class StateSnapshot:
    balance: int
    ledger_count: int

@dataclass(slots=True)
class InvariantResult:
    verdict: Verdict
    detail: str
    before: StateSnapshot | None = None
    after: StateSnapshot | None = None
    expected_balance_delta: int | None = None
    actual_balance_delta: int | None = None
    expected_ledger_delta: int | None = None
    actual_ledger_delta: int | None = None

@dataclass(slots=True)
class RunReport:
    target: str
    gateway: str
    records: list[RequestRecord] = field(default_factory=list)
    invariant: InvariantResult = field(default_factory=lambda: InvariantResult(Verdict.INCONCLUSIVE, "No assertion configured."))
    def to_dict(self) -> dict[str, Any]:
        return {"target": self.target, "gateway": self.gateway, "requests": [asdict(x) for x in self.records], "invariant": {**asdict(self.invariant), "verdict": self.invariant.verdict.value}}
