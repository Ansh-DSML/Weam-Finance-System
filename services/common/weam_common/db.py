"""
FILE: services/common/weam_common/db.py
DOES: Creates SQLAlchemy engines the same way for every service.
HOLDS: make_engine(url). In-memory SQLite (tests) shares one connection. File SQLite (the no-Docker stack) gets a real pool,
      WAL journal and a busy timeout so concurrent writers queue instead of crashing. Postgres gets a bounded pool
      (10 + 10 overflow, 5 s wait, pre-ping, recycle after 30 min) so overload fails fast instead of piling up.
"""
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool

PG_POOL = {"pool_size": 10, "max_overflow": 10, "pool_timeout": 5, "pool_recycle": 1800, "pool_pre_ping": True}


def _is_memory(url: str) -> bool:
    return url in ("sqlite://", "sqlite:///") or ":memory:" in url


def make_engine(url: str) -> Engine:
    if url.startswith("sqlite"):
        if _is_memory(url):                      # one in-memory database only exists inside one connection
            return create_engine(url, connect_args={"check_same_thread": False}, poolclass=StaticPool)
        engine = create_engine(url, connect_args={"check_same_thread": False, "timeout": 15})

        @event.listens_for(engine, "connect")
        def _pragmas(dbapi_conn, _record):       # pragma: no cover - exercised through the engine in tests
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA synchronous=NORMAL")
            cur.execute("PRAGMA busy_timeout=15000")
            cur.close()

        return engine
    return create_engine(url, **PG_POOL)
