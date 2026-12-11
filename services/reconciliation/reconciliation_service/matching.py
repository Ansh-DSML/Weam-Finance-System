"""
FILE: services/reconciliation/reconciliation_service/matching.py
DOES: Fuzzy unit-name matching and CSV parsing helpers for messy franchisee exports.
HOLDS: canonical_unit() using rapidfuzz, parse_csv() using pandas.
"""
import io

import pandas as pd
from rapidfuzz import fuzz, process, utils

from .schemas import UnitPeriod

REQUIRED = {"unit", "reported", "system", "deposits"}


def canonical_unit(name: str, known: list[str], threshold: int = 88) -> str:
    """Map 'Unit 042 - Austin' style names onto a canonical unit id when close enough."""
    if not known:
        return name
    hit = process.extractOne(name, known, scorer=fuzz.WRatio, processor=utils.default_process)
    return hit[0] if hit and hit[1] >= threshold else name


def parse_csv(text: str) -> list[UnitPeriod]:
    df = pd.read_csv(io.StringIO(text))
    df.columns = [c.strip().lower() for c in df.columns]
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if "period" not in df.columns:
        df["period"] = ""
    df["period"] = df["period"].fillna("").astype(str)
    return [UnitPeriod.model_validate({"unit": str(r.unit), "period": r.period, "reported": str(r.reported),
                                       "system": str(r.system), "deposits": str(r.deposits)})
            for r in df.itertuples(index=False)]
