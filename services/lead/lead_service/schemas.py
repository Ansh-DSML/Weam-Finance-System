"""
FILE: services/lead/lead_service/schemas.py
DOES: Request and response models (validation rules live here).
HOLDS: LeadIn with consent/honeypot rules and input cleaning (one-line names, lower-case email, five UTM keys), LeadOut, EventIn (allow-listed names, optional anonymous session id), FUNNEL and EVENT_NAMES.
"""
import re
from typing import Any

from pydantic import BaseModel, EmailStr, Field, field_validator

_CONTROL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f\u2028\u2029]")      # everything except tab and newline
_LINEBREAKS = re.compile(r"[\r\n\t\u2028\u2029]+")


class LeadIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    company: str = Field(min_length=2, max_length=160)
    locations: int = Field(ge=1, le=5000)
    message: str | None = Field(default=None, max_length=2000)
    stack: list[str] = Field(default_factory=list, max_length=20)
    consent: bool
    website: str = Field(default="", max_length=500)      # honeypot, real users leave it empty; the bound stops it being used to send a megabyte
    utm: dict[str, str] = Field(default_factory=dict)
    source_path: str | None = Field(default=None, max_length=200)

    @field_validator("name", "company", mode="before")
    @classmethod
    def _one_line(cls, v):
        """Names go into email subjects: no line breaks or control characters, whitespace tidied."""
        return " ".join(_CONTROL.sub("", _LINEBREAKS.sub(" ", v)).split()) if isinstance(v, str) else v

    @field_validator("message", mode="before")
    @classmethod
    def _text(cls, v):
        return _CONTROL.sub("", v).strip() or None if isinstance(v, str) else v

    @field_validator("email", mode="after")
    @classmethod
    def _lower(cls, v):
        return str(v).strip().lower()

    @field_validator("consent")
    @classmethod
    def _consent(cls, v):
        if not v:
            raise ValueError("consent is required")
        return v

    @field_validator("stack")
    @classmethod
    def _stack(cls, v):
        return [_CONTROL.sub("", s).strip()[:60] for s in v if s.strip()]

    @field_validator("utm")
    @classmethod
    def _utm(cls, v):
        """Only the five standard campaign keys, short values: a form cannot be used to store arbitrary data."""
        keys = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"}
        return {k: _CONTROL.sub("", s)[:100] for k, s in v.items() if k in keys}


class LeadOut(BaseModel):
    id: str
    status: str
    size_tier: str
    next_step: str


# The only event names the site sends. Anything else is rejected, so nobody can fill the table with junk names.
FUNNEL = ["hero_view", "connect_click", "hero_complete", "cta_click", "lead_submitted"]
EVENT_NAMES = frozenset(FUNNEL + ["calc_used", "wall_filter", "faq_open", "assistant_question", "sandbox_run", "form_start", "form_error"])


class EventIn(BaseModel):
    name: str = Field(pattern=r"^[a-z_]{2,40}$")
    sid: str | None = Field(default=None, pattern=r"^[A-Za-z0-9]{8,32}$")
    path: str = Field(max_length=200)
    props: dict[str, Any] = Field(default_factory=dict)
    ts: int | None = Field(default=None, ge=0, le=4_102_444_800_000)       # browser clock in milliseconds, up to the year 2100 (not used for anything yet)

    @field_validator("name")
    @classmethod
    def _known(cls, v):
        if v not in EVENT_NAMES:
            raise ValueError("unknown event name")
        return v

    @field_validator("props")
    @classmethod
    def _small(cls, v):
        if len(str(v)) > 1000:
            raise ValueError("props too large")
        return v
