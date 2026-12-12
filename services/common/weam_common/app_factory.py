"""
FILE: services/common/weam_common/app_factory.py
DOES: Builds a FastAPI app with the behaviour every service shares.
HOLDS: create_app(title, service, log_level, lifespan): /health endpoint, X-Request-ID header on every response, JSON
      logging, field-level 422 bodies (validation.py), and an optional lifespan so a service can start and stop background work (e.g. the lead event writer).
"""
import uuid
from typing import Any

from fastapi import FastAPI, Request

from . import __version__
from .logging import setup_logging
from .validation import install_validation_handler


def create_app(title: str, service: str, log_level: str = "INFO", lifespan: Any = None) -> FastAPI:
    setup_logging(log_level, service)
    app = FastAPI(title=title, version=__version__, docs_url="/docs", redoc_url=None, lifespan=lifespan)

    install_validation_handler(app)

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex
        response = await call_next(request)
        response.headers["X-Request-ID"] = rid
        return response

    @app.get("/health", tags=["ops"])
    def health():
        return {"status": "ok", "service": service}

    return app
