"""
FILE: services/calculator/calculator_service/api.py
DOES: HTTP routes for the estimate.
HOLDS: POST and GET /api/v1/calculator/estimate. GET takes the four inputs as query parameters and answers with Cache-Control (the result depends only on the
      inputs and the service settings), so the gateway and a CDN can serve the popular combinations, above all the default one every visitor starts with.
"""
from typing import Annotated

from fastapi import APIRouter, Query, Response

from .logic import estimate
from .schemas import EstimateIn, EstimateOut

CACHE_SECONDS = 600


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/calculator", tags=["calculator"])

    @router.post("/estimate", response_model=EstimateOut)
    def run(body: EstimateIn):
        return estimate(body, settings)

    @router.get("/estimate", response_model=EstimateOut)
    def run_get(q: Annotated[EstimateIn, Query()], response: Response):
        response.headers["Cache-Control"] = f"public, max-age={CACHE_SECONDS}, stale-while-revalidate=60"
        return estimate(q, settings)

    return router
