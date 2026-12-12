"""
FILE: services/assistant/assistant_service/analysis.py
DOES: Works out, for the demo dataset, what the reconciliation service would say about each unit, so the assistant and the sandbox never disagree.
HOLDS: Row (one unit with evidence, variance, variance %, status and royalty shortfall), rows(), totals(), by_region(), money()/pct() formatters. The same rule as
      services/reconciliation engine.match_unit (tolerance on system vs deposits, evidence, variance against evidence); a test in tests/ runs both on the same data.
      Decimal everywhere, never floats.
"""
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from .demo_data import ROYALTY_PCT, TOLERANCE_PCT, UNITS

CENT = Decimal("0.01")


def _q(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Row:
    unit: str
    region: str
    reported: Decimal
    system: Decimal
    deposits: Decimal
    evidence: Decimal
    variance: Decimal
    variance_pct: Decimal
    status: str                 # matched | variance | needs_review (same words as the reconciliation service)
    shortfall: Decimal

    @property
    def number(self) -> int:
        return int(self.unit.split()[-1])


def _row(u: dict) -> Row:
    reported, system, deposits = Decimal(u["reported"]), Decimal(u["system"]), Decimal(u["deposits"])
    base = max(system, deposits)
    disagree = (Decimal(0) if base == 0 else abs(system - deposits) / base * 100) > TOLERANCE_PCT
    evidence = deposits if disagree else max(system, deposits)
    variance = evidence - reported
    pct = Decimal(0) if evidence == 0 else variance / evidence * 100
    status = "needs_review" if disagree else ("variance" if abs(pct) > TOLERANCE_PCT else "matched")
    rate = ROYALTY_PCT / 100
    return Row(u["unit"], u["region"], reported, system, deposits, _q(evidence), _q(variance), _q(pct), status, _q(evidence * rate) - _q(reported * rate))


def rows() -> list[Row]:
    return [_row(u) for u in UNITS]


def totals(rs: list[Row] | None = None) -> dict[str, Decimal]:
    rs = rs if rs is not None else rows()
    return {"reported": sum((r.reported for r in rs), Decimal(0)), "system": sum((r.system for r in rs), Decimal(0)),
            "deposits": sum((r.deposits for r in rs), Decimal(0)), "evidence": sum((r.evidence for r in rs), Decimal(0)),
            "shortfall": sum((r.shortfall for r in rs), Decimal(0))}


def by_region(rs: list[Row] | None = None) -> dict[str, list[Row]]:
    out: dict[str, list[Row]] = {}
    for r in rs if rs is not None else rows():
        out.setdefault(r.region, []).append(r)
    return out


def money(x: Decimal, cents: bool = False) -> str:
    return f"-${-x:,.2f}" if x < 0 and cents else (f"-${-x:,.0f}" if x < 0 else (f"${x:,.2f}" if cents else f"${x:,.0f}"))


def pct(x: Decimal) -> str:
    return f"{x:.2f}%"
