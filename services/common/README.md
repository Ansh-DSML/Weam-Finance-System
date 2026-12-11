# weam_common

Shared plumbing for all Weam microservices. **No business logic belongs here.**

| Module | Purpose |
|---|---|
| `config.py` | `CommonSettings` base class: ENV, LOG_LEVEL, HMAC_SECRET, INTERNAL_API_KEY |
| `logging.py` | JSON logging setup |
| `app_factory.py` | `create_app()` -> FastAPI with `/health` and a request-id header |
| `security.py` | `require_internal_key` dependency and HMAC `verify_signature()` |
| `db.py` | `make_engine()` for SQLAlchemy (Postgres in prod, SQLite in tests) |

Services find it through `PYTHONPATH=services/common` locally and `COPY services/common` in the Docker image.
