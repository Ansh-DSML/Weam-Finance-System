"""
FILE: services/assistant/assistant_service/main.py
DOES: Creates the assistant FastAPI app.
HOLDS: build_app(settings, live) and lazy module-level app. `live` replaces the model call (tests pass a fake); the router is kept in app.state.assistant so tests can read its counters.
"""
from weam_common.app_factory import create_app

from .api import build_router
from .config import Settings, get_settings


def build_app(settings: Settings | None = None, live=None):
    settings = settings or get_settings()
    app = create_app("Weam assistant service", "assistant", settings.log_level)
    router = build_router(settings, live)
    app.state.assistant = router
    app.include_router(router)
    return app


def __getattr__(name):
    if name == "app":
        return build_app()
    raise AttributeError(name)
