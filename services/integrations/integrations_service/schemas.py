"""
FILE: services/integrations/integrations_service/schemas.py
DOES: Response models.
HOLDS: Category (with its connector count), Connector (sync_mode only when live and verified), Counts, CatalogueOut.
"""
from typing import Literal

from pydantic import BaseModel


class Category(BaseModel):
    key: str
    label: str
    count: int


class Connector(BaseModel):
    slug: str
    logo: str
    name: str
    category: str
    status: Literal["live", "beta", "on_request"]
    sync_mode: str | None                  # None unless live and verified
    sync_label: str
    verified_on: str | None = None


class Counts(BaseModel):
    live: int
    beta: int
    on_request: int
    total: int


class CatalogueOut(BaseModel):
    categories: list[Category]
    items: list[Connector]
    counts: Counts
