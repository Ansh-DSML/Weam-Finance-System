"""
FILE: services/assistant/assistant_service/schemas.py
DOES: Request and response models.
HOLDS: AskIn, Citation, AskOut.
"""
from pydantic import BaseModel, Field


class AskIn(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Citation(BaseModel):
    label: str
    ref: str


class AskOut(BaseModel):
    answer: str
    citations: list[Citation]
    mode: str
