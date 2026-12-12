"""
FILE: services/lead/tests/test_migrations.py
DOES: Proves the Alembic migrations create exactly the schema the models describe, on SQLite and on a real PostgreSQL server.
HOLDS: upgrade/downgrade round trip, a drift check (models changed without a migration = failure), the production start-up guard, the generated
      PostgreSQL SQL, and full app behaviour (a lead and its events stored) on Postgres. The Postgres tests use the pip-installed embedded server
      (pixeltable-pgserver, no Docker) and are skipped where it is not installed; CI runs them against a Postgres service instead (POSTGRES_TEST_URL).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from fastapi.testclient import TestClient
from lead_service import migrate
from lead_service.config import Settings
from lead_service.main import build_app
from lead_service.models import Base, Lead
from sqlalchemy import create_engine, inspect, select, text

GOOD = {"name": "Dana Cole", "email": "dana@brand.com", "company": "Brand Co", "locations": 120, "consent": True}


def drift(engine):
    with engine.connect() as conn:
        return compare_metadata(MigrationContext.configure(conn, opts={"compare_type": True}), Base.metadata)


def test_single_linear_history_with_a_head():
    from alembic.script import ScriptDirectory
    script = ScriptDirectory.from_config(migrate.alembic_config())
    assert len(script.get_heads()) == 1, "two heads means two people added a migration on the same parent: merge them"
    assert migrate.head_revision() == script.get_heads()[0]


def test_upgrade_on_sqlite_matches_the_models_and_downgrades_cleanly(tmp_path):
    url = f"sqlite:///{(tmp_path / 'm.db').as_posix()}"
    migrate.upgrade(url)
    engine = create_engine(url)
    assert drift(engine) == [], "models.py and the migrations disagree: write a new revision (alembic revision --autogenerate)"
    insp = inspect(engine)
    idx = {i["name"] for t in ("leads", "events") for i in insp.get_indexes(t)}
    assert {"ix_leads_email", "ix_leads_created_at", "ix_leads_email_kind_created_at", "ix_leads_notify_status_created_at", "ix_events_created_at"} <= idx
    migrate.command.downgrade(migrate.alembic_config(url), "base")
    assert set(inspect(engine).get_table_names()) <= {"alembic_version"}
    engine.dispose()


def test_upgrade_is_repeatable(tmp_path):
    url = f"sqlite:///{(tmp_path / 'r.db').as_posix()}"
    migrate.upgrade(url)
    migrate.upgrade(url)                                   # running the deploy step twice is harmless


def test_cli_upgrade_uses_the_environment_url(tmp_path):
    db = tmp_path / "cli.db"
    env = {**os.environ, "LEAD_DATABASE_URL": f"sqlite:///{db.as_posix()}", "WEAM_ENV_FILE": ""}
    r = subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=migrate.SERVICE_DIR, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert migrate.current_revision(create_engine(f"sqlite:///{db.as_posix()}")) == migrate.head_revision()


def test_production_refuses_to_start_on_an_unmigrated_database(tmp_path):
    url = f"sqlite:///{(tmp_path / 'p.db').as_posix()}"
    prod = {"env": "production", "hmac_secret": "x" * 32, "internal_api_key": "y" * 32, "database_url": url, "renotify_seconds": 0}
    with pytest.raises(RuntimeError, match="alembic upgrade head"):
        build_app(Settings(**prod))
    migrate.upgrade(url)
    build_app(Settings(**prod))                            # now it starts


def test_development_creates_tables_by_itself():
    app = build_app(Settings(database_url="sqlite://", renotify_seconds=0))
    assert {"leads", "events"} <= set(inspect(app.state.session_factory.kw["bind"]).get_table_names())


def test_generated_postgres_sql_has_the_indexes():
    r = subprocess.run([sys.executable, "-m", "alembic", "-x", "url=postgresql+psycopg://u:p@localhost/db", "upgrade", "head", "--sql"], cwd=migrate.SERVICE_DIR,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    sql = r.stdout
    for needle in ("CREATE TABLE leads", "CREATE TABLE events", "TIMESTAMP WITH TIME ZONE", "JSON NOT NULL", "CREATE INDEX ix_leads_email ", "CREATE INDEX ix_leads_created_at ", "INSERT INTO alembic_version"):
        assert needle in sql, needle


# ---- real PostgreSQL -------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def pg_url():
    """A throw-away Postgres: the CI service when POSTGRES_TEST_URL is set, else the embedded server kept outside OneDrive."""
    if os.getenv("POSTGRES_TEST_URL"):
        yield os.environ["POSTGRES_TEST_URL"]
        return
    try:
        import pixeltable_pgserver as pgserver
    except ImportError:
        pytest.skip("embedded Postgres (pixeltable-pgserver) not installed")
    d = Path(tempfile.mkdtemp(prefix="weam_pg_"))
    srv = pgserver.get_server(d, cleanup_mode="delete")
    try:
        srv.psql("CREATE DATABASE lead_test;")
        yield srv.get_uri().replace("postgresql://", "postgresql+psycopg://").rsplit("/", 1)[0] + "/lead_test"
    finally:
        srv.cleanup()


@pytest.fixture()
def pg(pg_url):
    engine = create_engine(pg_url)
    with engine.begin() as c:
        c.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))
    yield pg_url, engine
    engine.dispose()


def test_postgres_upgrade_matches_the_models_and_downgrades(pg):
    url, engine = pg
    migrate.upgrade(url)
    assert drift(engine) == []
    assert migrate.current_revision(engine) == migrate.head_revision()
    migrate.check_schema_current(engine)
    with engine.connect() as c:
        defs = {r[0]: r[1] for r in c.execute(text("select indexname, indexdef from pg_indexes where tablename='leads'"))}
    assert "(email, kind, created_at)" in defs["ix_leads_email_kind_created_at"] and "ix_leads_notify_status_created_at" in defs
    migrate.command.downgrade(migrate.alembic_config(url), "base")
    assert "leads" not in inspect(engine).get_table_names()


def test_the_service_runs_on_postgres_in_production_mode(pg, monkeypatch):
    url, engine = pg
    migrate.upgrade(url)
    s = Settings(env="production", hmac_secret="x" * 32, internal_api_key="y" * 32, database_url=url, notify_url="", renotify_seconds=0, events_flush_seconds=0)
    with TestClient(build_app(s)) as c:
        r = c.post("/api/v1/leads/pilot", json={**GOOD, "stack": ["QuickBooks"], "utm": {"utm_source": "g"}, "message": "héllo ✓"})
        assert r.status_code == 201
        assert c.post("/api/v1/leads/pilot", json=GOOD).json()["id"] == r.json()["id"], "duplicate check works on Postgres"
        assert c.post("/api/v1/leads/events", json={"name": "cta_click", "path": "/", "sid": "abcdef0123456789"}).status_code == 204
        assert c.get("/api/v1/leads/admin/funnel", headers={"X-Internal-Key": "y" * 32}).status_code == 200
    with engine.connect() as conn:
        row = conn.execute(select(Lead.stack, Lead.utm, Lead.message, Lead.created_at, Lead.notify_status)).one()
        assert row.stack == ["QuickBooks"] and row.utm == {"utm_source": "g"} and row.message == "héllo ✓"
        assert row.created_at.tzinfo is not None, "timestamps keep their time zone on Postgres"
        assert row.notify_status == "disabled"
        assert conn.execute(text("select count(*) from events")).scalar() == 1


def test_postgres_retention_and_erasure(pg):
    from datetime import UTC, datetime, timedelta

    from lead_service import retention
    from lead_service.models import Event
    from sqlalchemy.orm import sessionmaker
    url, engine = pg
    migrate.upgrade(url)
    factory = sessionmaker(engine, expire_on_commit=False)
    now = datetime.now(UTC)
    with factory() as s:
        s.add_all([Lead(kind="pilot", name="N N", email=f"e{i}@a.com", company="Co", locations=5, size_tier="full_system", created_at=now - timedelta(days=d))
                   for i, d in enumerate((5, 900, 1000))])
        s.add_all([Event(name="cta_click", path="/", created_at=now - timedelta(days=d)) for d in (1, 200, 300)])
        s.commit()
    assert retention.purge(factory, 24, 90) == {"leads": 2, "events": 2}
    assert retention.erase_email(factory, "E0@a.com") == 1


def test_concurrent_submissions_on_postgres_all_land(pg):
    from concurrent.futures import ThreadPoolExecutor
    url, engine = pg
    migrate.upgrade(url)
    s = Settings(database_url=url, notify_url="", renotify_seconds=0, events_flush_seconds=0, dedupe_minutes=0)
    with TestClient(build_app(s)) as c:
        with ThreadPoolExecutor(16) as pool:
            codes = list(pool.map(lambda i: c.post("/api/v1/leads/book-call", json={**GOOD, "email": f"u{i}@brand.com"}).status_code, range(200)))
    assert codes.count(201) == 200
    with engine.connect() as conn:
        assert conn.execute(text("select count(*) from leads")).scalar() == 200
