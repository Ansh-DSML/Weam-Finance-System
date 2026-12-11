"""
FILE: services/lead/lead_service/schemas.py
DOES: Request and response models (validation rules live here).
HOLDS: LeadIn with consent/honeypot rules, LeadOut, EventIn.
"""
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator


class LeadIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    company: str = Field(min_length=2, max_length=160)
    locations: int = Field(ge=1, le=5000)
    message: str | None = Field(default=None, max_length=2000)
    stack: list[str] = Field(default_factory=list, max_length=20)
    consent: bool
    website: str = ""                      # honeypot, real users leave it empty
    utm: dict[str, str] = Field(default_factory=dict)
    source_path: str | None = Field(default=None, max_length=200)

    @field_validator("consent")
    @classmethod
    def _consent(cls, v):
        if not v:
            raise ValueError("consent is required")
        return v

    @field_validator("stack")
    @classmethod
    def _stack(cls, v):
        return [s[:60] for s in v]


class LeadOut(BaseModel):
    id: str
    status: str
    size_tier: str
    next_step: str


class EventIn(BaseModel):
    name: str = Field(pattern=r"^[a-z_]{2,40}$")
    path: str = Field(max_length=200)
    props: dict[str, Any] = Field(default_factory=dict)
    ts: int | None = None

    @field_validator("props")
    @classmethod
    def _small(cls, v):
        if len(str(v)) > 1000:
            raise ValueError("props too large")
        return v
