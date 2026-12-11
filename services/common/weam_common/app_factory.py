"""
FILE: services/common/weam_common/app_factory.py
DOES: Builds a FastAPI app with the behaviour every service shares.
HOLDS: create_app(title, service): /health endpoint, X-Request-ID header on every response, JSON
      logging.
"""
import uuid

from fastapi import FastAPI, Request

from . import __version__
from .logging import setup_logging


def create_app(title: str, service: str, log_level: str = "INFO") -> FastAPI:
    setup_logging(log_level, service)
    app = FastAPI(title=title, version=__version__, docs_url="/docs", redoc_url=None)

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
