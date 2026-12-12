"""
FILE: services/calculator/calculator_service/logic.py
DOES: The calculation itself, in Decimal so money never suffers float rounding.
HOLDS: estimate(inputs, settings) returning plain numbers, the low/expected/high range, the path and CTA hint, and the formula as readable steps. Pure function:
      easy to test. The steps are built from the same numbers the maths uses, so the explanation on the page can never drift from the result.
"""
from decimal import ROUND_HALF_UP, Decimal

from .config import Settings
from .schemas import EstimateIn

LABELS = {
    "full_system": "All-in-one finance system",
    "overlay": "Intelligence layer on top of your systems",
}
QUARTER_MONTHS = 3
BASE_CLOSE_DAYS = 20          # hours scale with the length of the close, with a 20-day close as the reference


def _r(x: Decimal) -> int:
    return int(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _d(x: float) -> Decimal:
    return Decimal(str(x))


def _fmt(x: float) -> str:
    return f"{x:g}"


def _usd(x: int) -> str:
    return f"${x:,}"


def estimate(i: EstimateIn, s: Settings) -> dict:
    loc = Decimal(i.locations)
    sales = _d(i.avg_unit_revenue)
    royalty = _d(i.royalty_rate_pct) / 100
    royalty_base = loc * sales * royalty                                    # what the royalty rate should bring in each year

    def leak(under_pct: float) -> Decimal:
        return royalty_base * _d(under_pct) / 100

    close_factor = Decimal(i.close_days) / BASE_CLOSE_DAYS

    def hours(share: float) -> Decimal:
        return loc * _d(s.minutes_per_location_per_month) * QUARTER_MONTHS / 60 * _d(share) * close_factor

    expected, low, high = _r(leak(s.understatement_pct)), _r(leak(s.understatement_low_pct)), _r(leak(s.understatement_high_pct))
    path = "full_system" if i.locations <= 100 else "overlay"
    return {
        "annual_leakage_usd": expected,
        "annual_leakage_low_usd": low,
        "annual_leakage_high_usd": high,
        "hours_reclaimed_per_quarter": _r(hours(s.automation_share)),
        "hours_reclaimed_low": _r(hours(s.automation_share_low)),
        "hours_reclaimed_high": _r(hours(s.automation_share_high)),
        "recommended_path": path,
        "recommended_path_label": LABELS[path],
        "recommended_cta": "pilot" if Decimal(expected) >= _d(s.pilot_threshold_usd) else "book",
        "assumptions": {
            "understatement_pct": s.understatement_pct,
            "understatement_low_pct": s.understatement_low_pct,
            "understatement_high_pct": s.understatement_high_pct,
            "minutes_per_location_per_month": s.minutes_per_location_per_month,
            "automation_share": s.automation_share,
            "automation_share_low": s.automation_share_low,
            "automation_share_high": s.automation_share_high,
        },
        "formula": [
            {"label": "Royalties your brand should collect each year", "value": f"{i.locations:,} locations x {_usd(_r(sales))} sales x {_fmt(i.royalty_rate_pct)}% = {_usd(_r(royalty_base))}"},
            {"label": "Share assumed to go unreported", "value": f"{_fmt(s.understatement_pct)}% (range {_fmt(s.understatement_low_pct)}% to {_fmt(s.understatement_high_pct)}%)"},
            {"label": "Annual leakage", "value": f"{_usd(_r(royalty_base))} x {_fmt(s.understatement_pct)}% = {_usd(expected)} (range {_usd(low)} to {_usd(high)})"},
            {"label": "Manual reconciliation time", "value": f"{_fmt(s.minutes_per_location_per_month)} minutes per location per month, scaled by your {i.close_days}-day close against a {BASE_CLOSE_DAYS}-day reference"},
            {"label": "Share Weam can automate", "value": f"{_fmt(s.automation_share * 100)}% (range {_fmt(s.automation_share_low * 100)}% to {_fmt(s.automation_share_high * 100)}%)"},
            {"label": "Hours reclaimed per quarter", "value": f"{_r(hours(s.automation_share))} (range {_r(hours(s.automation_share_low))} to {_r(hours(s.automation_share_high))})"},
        ],
        "disclaimer": f"Illustrative estimate assuming {s.understatement_pct:g}% of royalty-bearing sales go unreported. "
                      "Your real figure comes from the pilot.",
    }
