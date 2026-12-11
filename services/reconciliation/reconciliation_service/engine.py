"""
FILE: services/reconciliation/reconciliation_service/engine.py
DOES: The three-way match algorithm.
HOLDS: match_unit() and match_all(): evidence selection, variance, royalty shortfall and flags,
      all in Decimal.
"""
from decimal import ROUND_HALF_UP, Decimal

from .schemas import Rules, UnitPeriod, UnitResult

CENT = Decimal("0.01")


def _q(x: Decimal) -> Decimal:
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def _pct_diff(a: Decimal, b: Decimal) -> Decimal:
    base = max(a, b)
    return Decimal(0) if base == 0 else abs(a - b) / base * 100


def match_unit(u: UnitPeriod, rules: Rules) -> UnitResult:
    flags: list[str] = []
    tol = rules.tolerance_pct
    if _pct_diff(u.system, u.deposits) > tol:
        status, evidence = "needs_review", u.deposits           # cash is the harder evidence, but a human must look
        flags.append("system_vs_deposits_disagree")
    else:
        evidence = u.system if u.system >= u.deposits else u.deposits
        status = "matched"
    variance = evidence - u.reported
    var_pct = Decimal(0) if evidence == 0 else variance / evidence * 100
    if status == "matched" and abs(var_pct) > tol:
        status = "variance"
    if variance > 0 and abs(var_pct) > tol:
        flags.append("under_reported")
    elif variance < 0 and abs(var_pct) > tol:
        flags.append("over_reported")
    rate = rules.royalty_pct / 100
    rep, exp = _q(u.reported * rate), _q(evidence * rate)
    return UnitResult(unit=u.unit, period=u.period, status=status, evidence=_q(evidence), variance=_q(variance),
                      variance_pct=_q(var_pct), royalty_reported=rep, royalty_expected=exp,
                      royalty_shortfall=_q(exp - rep), flags=flags)


def match_all(units: list[UnitPeriod], rules: Rules):
    results = [match_unit(u, rules) for u in units]
    summary = {
        "units": len(results),
        "matched": sum(r.status == "matched" for r in results),
        "variance": sum(r.status == "variance" for r in results),
        "needs_review": sum(r.status == "needs_review" for r in results),
        "total_royalty_shortfall": str(_q(sum((r.royalty_shortfall for r in results), Decimal(0)))),
    }
    return results, summary
