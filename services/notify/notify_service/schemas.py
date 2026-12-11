"""
FILE: services/notify/notify_service/schemas.py
DOES: The payload the lead service sends.
HOLDS: LeadNotice.
"""
from pydantic import BaseModel, EmailStr


class LeadNotice(BaseModel):
    id: str
    kind: str
    name: str
    email: EmailStr
    company: str
    locations: int
    size_tier: str
    message: str | None = None
    stack: list[str] = []
