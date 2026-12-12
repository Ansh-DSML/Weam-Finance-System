"""
FILE: services/lead/migrations/env.py
DOES: Alembic environment: connects to the lead database and compares it with lead_service.models.
HOLDS: Online and offline (SQL script) runners. The URL comes from, in order: a connection passed in by code/tests, `-x url=...`, sqlalchemy.url, LEAD_DATABASE_URL.
"""
import sys
from pathlib import Path

for _p in (Path(__file__).resolve().parents[1], Path(__file__).resolve().parents[2] / "common"):    # services/lead and services/common, wherever alembic is started from
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from alembic import context  # noqa: E402
from lead_service.config import get_settings  # noqa: E402
from lead_service.models import Base  # noqa: E402
from sqlalchemy import create_engine, pool  # noqa: E402

config = context.config
target_metadata = Base.metadata


def _url() -> str:
    return context.get_x_argument(as_dictionary=True).get("url") or config.get_main_option("sqlalchemy.url") or get_settings().database_url


def run_offline() -> None:
    context.configure(url=_url(), target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"}, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


def run_online() -> None:
    connection = config.attributes.get("connection")
    if connection is None:
        engine = create_engine(_url(), poolclass=pool.NullPool)
        with engine.connect() as connection:
            _migrate(connection)
        return
    _migrate(connection)


def _migrate(connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_offline()
else:
    run_online()
