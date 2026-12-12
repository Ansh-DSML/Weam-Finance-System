"""
FILE: services/reconciliation/reconciliation_service/matching.py
DOES: Fuzzy unit-name matching and CSV parsing helpers for messy franchisee exports.
HOLDS: canonical_unit() using rapidfuzz, parse_csv() using pandas (everything read as text so amounts stay exact; stops after max_rows so a large file costs no more than a small one).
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


def parse_csv(text: str, max_rows: int = 500) -> list[UnitPeriod]:
    """Rows of a franchisee export. More than max_rows is an error (never silently cut), blank amounts are errors, columns are matched ignoring case and spaces."""
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False, nrows=max_rows + 1)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if len(df) > max_rows:
        raise ValueError(f"this demo reads at most {max_rows} rows")
    if len(df) == 0:
        raise ValueError("the file has no rows")
    if "period" not in df.columns:
        df["period"] = ""
    return [UnitPeriod.model_validate({"unit": r.unit.strip(), "period": r.period.strip(), "reported": r.reported.strip().replace(",", "").lstrip("$"),
                                       "system": r.system.strip().replace(",", "").lstrip("$"), "deposits": r.deposits.strip().replace(",", "").lstrip("$")})
            for r in df.itertuples(index=False)]
