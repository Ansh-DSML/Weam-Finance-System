"""
FILE: services/integrations/integrations_service/api.py
DOES: Catalogue routes.
HOLDS: GET catalogue (optional category and status filters; counts always describe the whole catalogue) and GET one connector.
"""
from typing import Literal

from fastapi import APIRouter, HTTPException

from .repository import load
from .schemas import CatalogueOut, Connector


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])

    @router.get("/catalogue", response_model=CatalogueOut)
    def catalogue(category: str | None = None, status: Literal["live", "beta", "on_request"] | None = None):
        data = load(settings.data_file)
        items = [i for i in data["items"] if (not category or i["category"] == category) and (not status or i["status"] == status)]
        return {**data, "items": items}

    @router.get("/{slug}", response_model=Connector)
    def one(slug: str):
        for i in load(settings.data_file)["items"]:
            if i["slug"] == slug:
                return i
        raise HTTPException(404, "unknown connector")

    return router
