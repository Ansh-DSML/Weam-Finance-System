"""
FILE: services/reconciliation/reconciliation_service/schemas.py
DOES: Models for rules, unit-periods and results.
HOLDS: Rules, UnitPeriod, UnitResult, MatchRequest, MatchResponse, CsvRequest.
"""
from decimal import Decimal

from pydantic import BaseModel, Field


class Rules(BaseModel):
    royalty_pct: Decimal = Field(ge=0, le=100)
    tolerance_pct: Decimal = Field(default=Decimal("1.0"), ge=0, le=20)


class UnitPeriod(BaseModel):
    unit: str
    period: str = ""
    reported: Decimal = Field(ge=0)
    system: Decimal = Field(ge=0)
    deposits: Decimal = Field(ge=0)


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
    units: list[UnitPeriod] = Field(min_length=1, max_length=5000)


class MatchResponse(BaseModel):
    results: list[UnitResult]
    summary: dict


class CsvRequest(BaseModel):
    rules: Rules
    csv_text: str = Field(max_length=2_000_000)
