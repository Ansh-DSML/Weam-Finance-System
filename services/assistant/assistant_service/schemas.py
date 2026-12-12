"""
FILE: services/assistant/assistant_service/schemas.py
DOES: Request and response models.
HOLDS: AskIn (3 to 500 characters), Citation (label shown to the visitor, ref = the row or rule it comes from), AskOut (answer, citations, mode demo|live|guarded, intent for
      analytics and tests; never the visitor's text).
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
    intent: str | None = None
