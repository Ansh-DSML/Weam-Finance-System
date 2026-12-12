"""
FILE: services/lead/lead_service/models.py
DOES: SQLAlchemy tables for leads and tracking events.
HOLDS: Lead (contact, company, locations, size_tier, UTM, status, notification state) and Event (name, path, props, sid = anonymous per-visit id for funnels).
      Every change here needs an Alembic revision in services/lead/migrations/versions (a test fails when the two drift apart).
"""
import uuid
from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Index, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _now():
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class Lead(Base):
    __tablename__ = "leads"
    __table_args__ = (
        Index("ix_leads_email_kind_created_at", "email", "kind", "created_at"),     # duplicate check: same person, same form, last few minutes
        Index("ix_leads_notify_status_created_at", "notify_status", "created_at"),  # the retry sweep looks for unsent leads
    )
    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid.uuid4().hex)
    kind: Mapped[str] = mapped_column(String(16), index=True)          # book-call | pilot
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), index=True)
    company: Mapped[str] = mapped_column(String(160))
    locations: Mapped[int] = mapped_column(Integer)
    size_tier: Mapped[str] = mapped_column(String(16))                 # full_system | overlay
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    stack: Mapped[list] = mapped_column(JSON, default=list)
    utm: Mapped[dict] = mapped_column(JSON, default=dict)
    source_path: Mapped[str | None] = mapped_column(String(200), nullable=True)
    status: Mapped[str] = mapped_column(String(16), default="new")
    notify_status: Mapped[str] = mapped_column(String(16), default="pending")   # pending | sent | partial | failed | disabled
    notify_result: Mapped[dict] = mapped_column(JSON, default=dict)             # channel -> sent | failed: reason | skipped
    notify_attempts: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)


class Event(Base):
    __tablename__ = "events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(40), index=True)
    path: Mapped[str] = mapped_column(String(200))
    props: Mapped[dict] = mapped_column(JSON, default=dict)
    sid: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)     # random per browser session, never an identity
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)
