"""
FILE: services/calculator/calculator_service/schemas.py
DOES: Input bounds and output shape of the estimate endpoint.
HOLDS: EstimateIn (validated ranges), Step and EstimateOut (expected figure, low/high range, path, assumptions, the formula as readable steps, disclaimer).
"""
from pydantic import BaseModel, Field


class EstimateIn(BaseModel):
    locations: int = Field(ge=1, le=2000)
    avg_unit_revenue: float = Field(ge=100_000, le=10_000_000)
    royalty_rate_pct: float = Field(ge=0.5, le=15)
    close_days: int = Field(default=20, ge=1, le=60)


class Step(BaseModel):
    label: str
    value: str


class EstimateOut(BaseModel):
    annual_leakage_usd: int                 # expected
    annual_leakage_low_usd: int
    annual_leakage_high_usd: int
    hours_reclaimed_per_quarter: int        # expected
    hours_reclaimed_low: int
    hours_reclaimed_high: int
    recommended_path: str
    recommended_path_label: str
    recommended_cta: str
    assumptions: dict
    formula: list[Step]
    disclaimer: str
