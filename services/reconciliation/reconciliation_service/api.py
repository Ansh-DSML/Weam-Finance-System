"""
FILE: services/reconciliation/reconciliation_service/api.py
DOES: HTTP routes of the reconciliation service.
HOLDS: sample, match and match-csv. The public demo limits (units per request, csv size) are enforced here and answer 413/422 with a plain sentence.
"""
from fastapi import APIRouter, HTTPException
from pydantic import ValidationError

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
        if len(body.units) > settings.max_units:
            raise HTTPException(413, f"this demo takes at most {settings.max_units} units at a time")
        results, summary = match_all(body.units, body.rules)
        return {"results": results, "summary": summary}

    @router.post("/match-csv", response_model=MatchResponse)
    def match_csv(body: CsvRequest):
        if len(body.csv_text.encode("utf-8")) > settings.max_csv_bytes:
            raise HTTPException(413, f"this demo reads files up to {settings.max_csv_bytes // 1000} KB")
        try:
            units = parse_csv(body.csv_text, settings.max_units)
        except ValidationError as exc:
            first = exc.errors()[0]
            raise HTTPException(422, f"row {first['loc'][0] if first['loc'] else '?'}: {first['msg']}") from exc
        except Exception as exc:
            raise HTTPException(422, f"could not read csv: {exc}") from exc
        results, summary = match_all(units, body.rules)
        return {"results": results, "summary": summary}

    return router
