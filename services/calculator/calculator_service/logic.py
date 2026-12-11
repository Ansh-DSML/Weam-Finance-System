"""
FILE: services/calculator/calculator_service/logic.py
DOES: The calculation itself, in Decimal so money never suffers float rounding.
HOLDS: estimate(inputs, settings) returning plain numbers and labels. Pure function: easy to
      test.
"""
from decimal import ROUND_HALF_UP, Decimal

from .config import Settings
from .schemas import EstimateIn

LABELS = {
    "full_system": "All-in-one finance system",
    "overlay": "Intelligence layer on top of your systems",
}


def _r(x: Decimal) -> int:
    return int(x.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def estimate(i: EstimateIn, s: Settings) -> dict:
    loc = Decimal(i.locations)
    leak = loc * Decimal(str(i.avg_unit_revenue)) * Decimal(str(i.royalty_rate_pct)) / 100 * Decimal(str(s.understatement_pct)) / 100
    hours = (loc * Decimal(str(s.minutes_per_location_per_month)) * 3 / 60 * Decimal(str(s.automation_share))
             * Decimal(i.close_days) / 20)
    path = "full_system" if i.locations <= 100 else "overlay"
    return {
        "annual_leakage_usd": _r(leak),
        "hours_reclaimed_per_quarter": _r(hours),
        "recommended_path": path,
        "recommended_path_label": LABELS[path],
        "recommended_cta": "pilot" if leak >= Decimal(str(s.pilot_threshold_usd)) else "book",
        "assumptions": {
            "understatement_pct": s.understatement_pct,
            "minutes_per_location_per_month": s.minutes_per_location_per_month,
            "automation_share": s.automation_share,
        },
        "disclaimer": f"Illustrative estimate assuming {s.understatement_pct:g}% of royalty-bearing sales go unreported. "
                      "Your real figure comes from the pilot.",
    }
