"""
FILE: services/calculator/calculator_service/api.py
DOES: HTTP route for the estimate.
HOLDS: POST /api/v1/calculator/estimate.
"""
from fastapi import APIRouter

from .logic import estimate
from .schemas import EstimateIn, EstimateOut


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/calculator", tags=["calculator"])

    @router.post("/estimate", response_model=EstimateOut)
    def run(body: EstimateIn):
        return estimate(body, settings)

    return router
