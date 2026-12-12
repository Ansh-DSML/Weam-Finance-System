"""
FILE: services/lead/lead_service/main.py
DOES: Creates the lead FastAPI app and wires database, routes and background work.
HOLDS: build_app(settings=None) used by uvicorn (module-level app) and by tests. In development the tables are created on start; in prod/staging
      the app refuses to start unless Alembic has brought the database to the latest revision. Lifespan runs the event writer, the notification workers and the retry sweep.
"""
import asyncio
import contextlib

from sqlalchemy.orm import sessionmaker
from weam_common.app_factory import create_app
from weam_common.config import PROTECTED_ENVS
from weam_common.db import make_engine

from .api import build_router
from .config import Settings, get_settings
from .events import EventBuffer, writer_lifespan
from .migrate import check_schema_current
from .models import Base
from .outbox import run_sweeper


def build_app(settings: Settings | None = None):
    settings = settings or get_settings()
    engine = make_engine(settings.database_url)
    if settings.env.strip().lower() in PROTECTED_ENVS:
        check_schema_current(engine)                 # production: only migrations change the schema
    else:
        Base.metadata.create_all(engine)             # development and tests: tables appear on their own
    factory = sessionmaker(engine, expire_on_commit=False)
    events = EventBuffer(factory, settings.events_flush_seconds, settings.events_batch_size, settings.events_buffer_max)

    router, dispatcher = build_router(settings, factory, events)

    @contextlib.asynccontextmanager
    async def lifespan(_app):
        sweeper = asyncio.create_task(run_sweeper(settings, factory)) if settings.renotify_seconds > 0 and settings.notify_url else None
        try:
            async with writer_lifespan(events):
                yield
        finally:
            if sweeper:
                sweeper.cancel()
            dispatcher.close()

    app = create_app("Weam lead service", "lead", settings.log_level, lifespan=lifespan)
    app.state.events = events
    app.state.session_factory = factory
    app.state.dispatcher = dispatcher
    app.include_router(router)
    return app


def __getattr__(name):  # lazy module-level `app` for uvicorn; importing in tests creates no DB file
    if name == "app":
        return build_app()
    raise AttributeError(name)
