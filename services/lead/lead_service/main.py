"""
FILE: services/lead/lead_service/main.py
DOES: Creates the lead FastAPI app and wires database and routes.
HOLDS: build_app(settings=None) used by uvicorn (module-level app) and by tests.
"""
from sqlalchemy.orm import sessionmaker
from weam_common.app_factory import create_app
from weam_common.db import make_engine

from .api import build_router
from .config import Settings, get_settings
from .models import Base


def build_app(settings: Settings | None = None):
    settings = settings or get_settings()
    app = create_app("Weam lead service", "lead", settings.log_level)
    engine = make_engine(settings.database_url)
    Base.metadata.create_all(engine)        # dev convenience; production uses Alembic migrations (plan phase 4)
    app.include_router(build_router(settings, sessionmaker(engine, expire_on_commit=False)))
    return app


def __getattr__(name):  # lazy module-level `app` for uvicorn; importing in tests creates no DB file
    if name == "app":
        return build_app()
    raise AttributeError(name)
