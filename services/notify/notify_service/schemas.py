"""
FILE: services/notify/notify_service/schemas.py
DOES: The payloads the lead service sends.
HOLDS: LeadNotice (the lead, with UTM and source page, and optionally the only channels to (re)send) and AlertNotice (a team alert).
"""
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field, StringConstraints

Short = Annotated[str, StringConstraints(max_length=100)]          # one tag, one campaign value, one channel name


class LeadNotice(BaseModel):
    """Sent by the lead service only (the notify service is not reachable from outside), but bounded like the public form it comes from."""
    id: str = Field(max_length=64)
    kind: str = Field(max_length=20)
    name: str = Field(max_length=120)
    email: EmailStr
    company: str = Field(max_length=160)
    locations: int = Field(ge=1, le=5000)
    size_tier: str = Field(max_length=40)
    message: str | None = Field(default=None, max_length=2000)
    stack: list[Short] = Field(default=[], max_length=20)
    utm: dict[Short, Short] = Field(default={}, max_length=10)
    source_path: str | None = Field(default=None, max_length=200)
    channels: list[Short] | None = Field(default=None, max_length=10)       # None = all channels; a list = retry only these


class AlertNotice(BaseModel):
    subject: str = Field(max_length=200)
    text: str = Field(max_length=4000)
