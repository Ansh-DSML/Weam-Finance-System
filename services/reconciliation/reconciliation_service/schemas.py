"""
FILE: services/reconciliation/reconciliation_service/schemas.py
DOES: Models for rules, unit-periods and results.
HOLDS: Rules, UnitPeriod (amounts capped at one trillion so the cent arithmetic can never overflow), UnitResult, MatchRequest, MatchResponse, CsvRequest.
      The number of units and the csv size are limited by the settings, checked in the routes.
"""
from decimal import Decimal

from pydantic import BaseModel, Field

MAX_AMOUNT = Decimal("1000000000000")        # 10^12: far beyond any unit's monthly sales, small enough that amount x rate still fits 28 digits with cents


class Rules(BaseModel):
    royalty_pct: Decimal = Field(ge=0, le=100)
    tolerance_pct: Decimal = Field(default=Decimal("1.0"), ge=0, le=20)


class UnitPeriod(BaseModel):
    unit: str = Field(max_length=80)
    period: str = Field(default="", max_length=20)
    reported: Decimal = Field(ge=0, le=MAX_AMOUNT)
    system: Decimal = Field(ge=0, le=MAX_AMOUNT)
    deposits: Decimal = Field(ge=0, le=MAX_AMOUNT)


class UnitResult(BaseModel):
    unit: str
    period: str
    status: str                      # matched | variance | needs_review
    evidence: Decimal
    variance: Decimal                # evidence - reported (positive = under-reported)
    variance_pct: Decimal
    royalty_reported: Decimal
    royalty_expected: Decimal
    royalty_shortfall: Decimal
    flags: list[str]


class MatchRequest(BaseModel):
    rules: Rules
    units: list[UnitPeriod] = Field(min_length=1, max_length=5000)      # the demo limit (max_units, default 500) answers 413 first; this is the hard ceiling


class MatchResponse(BaseModel):
    results: list[UnitResult]
    summary: dict


class CsvRequest(BaseModel):
    rules: Rules
    csv_text: str = Field(max_length=2_000_000)                         # the demo limit (max_csv_bytes, default 200 KB) answers 413 first; this is the hard ceiling
