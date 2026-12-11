"""
FILE: services/reconciliation/reconciliation_service/api.py
DOES: HTTP routes of the reconciliation service.
HOLDS: sample, match and match-csv.
"""
from fastapi import APIRouter, HTTPException

from .engine import match_all
from .matching import parse_csv
from .schemas import CsvRequest, MatchRequest, MatchResponse

SAMPLE = {
    "rules": {"royalty_pct": "6", "tolerance_pct": "1.0"},
    "units": [
        {"unit": "Unit 042", "period": "2026-10", "reported": "118400", "system": "124950", "deposits": "124950"},
        {"unit": "Unit 017", "period": "2026-10", "reported": "98000", "system": "98000", "deposits": "98000"},
        {"unit": "Unit 088", "period": "2026-10", "reported": "76000", "system": "81500", "deposits": "76100"},
    ],
}


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/reconciliation", tags=["reconciliation"])

    @router.get("/sample")
    def sample():
        return SAMPLE

    @router.post("/match", response_model=MatchResponse)
    def match(body: MatchRequest):
        results, summary = match_all(body.units, body.rules)
        return {"results": results, "summary": summary}

    @router.post("/match-csv", response_model=MatchResponse)
    def match_csv(body: CsvRequest):
        try:
            units = parse_csv(body.csv_text)
        except Exception as exc:
            raise HTTPException(422, f"could not read csv: {exc}") from exc
        results, summary = match_all(units, body.rules)
        return {"results": results, "summary": summary}

    return router
