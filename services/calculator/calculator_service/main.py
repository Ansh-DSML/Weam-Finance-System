"""
FILE: services/calculator/calculator_service/main.py
DOES: Creates the calculator FastAPI app.
HOLDS: build_app() and a lazy module-level app for uvicorn.
"""
from weam_common.app_factory import create_app

from .api import build_router
from .config import Settings, get_settings


def build_app(settings: Settings | None = None):
    settings = settings or get_settings()
    app = create_app("Weam calculator service", "calculator", settings.log_level)
    app.include_router(build_router(settings))
    return app


def __getattr__(name):
    if name == "app":
        return build_app()
    raise AttributeError(name)
