"""
FILE: services/reconciliation/reconciliation_service/main.py
DOES: Creates the reconciliation FastAPI app.
HOLDS: build_app() and lazy module-level app.
"""
from weam_common.app_factory import create_app

from .api import build_router
from .config import Settings, get_settings


def build_app(settings: Settings | None = None):
    settings = settings or get_settings()
    app = create_app("Weam reconciliation service", "reconciliation", settings.log_level)
    app.include_router(build_router(settings))
    return app


def __getattr__(name):
    if name == "app":
        return build_app()
    raise AttributeError(name)
