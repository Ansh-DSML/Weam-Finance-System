"""
FILE: services/integrations/integrations_service/main.py
DOES: Creates the integrations FastAPI app.
HOLDS: build_app() (refuses to start on a catalogue that breaks the rules, so a bad edit fails the deploy and not the visitors) and lazy module-level app.
"""
from weam_common.app_factory import create_app

from .api import build_router
from .config import Settings, get_settings
from .repository import load


def build_app(settings: Settings | None = None):
    settings = settings or get_settings()
    app = create_app("Weam integrations service", "integrations", settings.log_level)
    load(settings.data_file)                      # raises with every problem listed
    app.include_router(build_router(settings))
    return app


def __getattr__(name):
    if name == "app":
        return build_app()
    raise AttributeError(name)
