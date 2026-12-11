"""
FILE: services/integrations/integrations_service/schemas.py
DOES: Response models.
HOLDS: Connector, Category, CatalogueOut.
"""
from pydantic import BaseModel


class Category(BaseModel):
    key: str
    label: str


class Connector(BaseModel):
    slug: str
    logo: str
    name: str
    category: str
    sync_mode: str
    status: str
    sync_label: str


class CatalogueOut(BaseModel):
    categories: list[Category]
    items: list[Connector]
