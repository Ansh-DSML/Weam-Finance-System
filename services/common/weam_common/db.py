"""
FILE: services/common/weam_common/db.py
DOES: Creates SQLAlchemy engines the same way for every service.
HOLDS: make_engine(url): pool_pre_ping for Postgres, StaticPool + thread-safe flag for SQLite
      test databases.
"""
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool


def make_engine(url: str) -> Engine:
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False}, poolclass=StaticPool)
    return create_engine(url, pool_pre_ping=True)
