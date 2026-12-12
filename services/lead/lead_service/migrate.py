"""
FILE: services/lead/lead_service/migrate.py
DOES: Small helpers around Alembic so the app and the tests can upgrade the database and verify it is current.
HOLDS: alembic_config(url), upgrade(url), head_revision(), current_revision(engine), check_schema_current(engine) used at startup outside development.
"""
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import Engine

SERVICE_DIR = Path(__file__).resolve().parents[1]


def alembic_config(url: str | None = None) -> Config:
    cfg = Config(str(SERVICE_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(SERVICE_DIR / "migrations"))
    if url:
        cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def upgrade(url: str, revision: str = "head") -> None:
    command.upgrade(alembic_config(url), revision)


def head_revision() -> str | None:
    return ScriptDirectory.from_config(alembic_config()).get_current_head()


def current_revision(engine: Engine) -> str | None:
    with engine.connect() as conn:
        return MigrationContext.configure(conn).get_current_revision()


def check_schema_current(engine: Engine) -> None:
    """Refuse to start against a database that has not been migrated: better a loud start failure than errors on the first lead."""
    have, want = current_revision(engine), head_revision()
    if have != want:
        raise RuntimeError(f"lead database is at revision {have!r} but the code expects {want!r}: run `alembic upgrade head` in services/lead")
