"""
FILE: services/integrations/integrations_service/api.py
DOES: Catalogue routes.
HOLDS: GET catalogue (with optional category filter) and GET one connector.
"""
from fastapi import APIRouter, HTTPException

from .repository import load
from .schemas import CatalogueOut, Connector


def build_router(settings) -> APIRouter:
    router = APIRouter(prefix="/api/v1/integrations", tags=["integrations"])

    @router.get("/catalogue", response_model=CatalogueOut)
    def catalogue(category: str | None = None):
        data = load(settings.data_file)
        if category:
            data["items"] = [i for i in data["items"] if i["category"] == category]
        return data

    @router.get("/{slug}", response_model=Connector)
    def one(slug: str):
        for i in load(settings.data_file)["items"]:
            if i["slug"] == slug:
                return i
        raise HTTPException(404, "unknown connector")

    return router
