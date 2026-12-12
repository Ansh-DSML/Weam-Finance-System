"""
FILE: services/common/weam_common/validation.py
DOES: Turns pydantic validation failures into short, plain messages per field, so a form can say what is wrong next to the field.
HOLDS: friendly_errors(errors) -> {field: message} and install_validation_handler(app). The 422 body keeps FastAPI's standard "detail" list and adds
      "errors" (a map) and "message" (one sentence). Messages never repeat what the visitor typed.
"""
from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

GENERIC = "Please check the highlighted fields and try again."

# Fields where the plain wording matters most (the lead forms). Anything else falls back to the type-based message.
FIELD_MESSAGES = {
    "name": "Enter your name.",
    "email": "Enter a work email like name@company.com.",
    "company": "Enter your company name.",
    "locations": "Enter how many locations you have, as a whole number from 1 to 5000.",
    "consent": "Please tick the box so we can reply to you.",
}


def _message(err: dict[str, Any], field: str) -> str:
    kind = str(err.get("type", ""))
    ctx = err.get("ctx") or {}
    if field in FIELD_MESSAGES and kind != "string_too_long":
        return FIELD_MESSAGES[field]
    if kind == "missing":
        return "This field is required."
    if kind == "string_too_short":
        return f"Use at least {ctx.get('min_length', 1)} characters."
    if kind == "string_too_long":
        return f"Use at most {ctx.get('max_length', '')} characters.".replace("  ", " ")
    if kind in {"int_parsing", "float_parsing", "int_from_float"}:
        return "Enter a number."
    if kind in {"greater_than_equal", "greater_than"}:
        return f"Enter a number of at least {ctx.get('ge', ctx.get('gt', ''))}."
    if kind in {"less_than_equal", "less_than"}:
        return f"Enter a number of at most {ctx.get('le', ctx.get('lt', ''))}."
    if kind == "too_long":
        return f"Use at most {ctx.get('max_length', '')} items."
    return "This value is not valid."


def friendly_errors(errors: Sequence[Any]) -> dict[str, str]:
    """{field: message} using the field name after 'body' or 'query'. The first problem per field wins."""
    out: dict[str, str] = {}
    for err in errors:
        loc = [str(p) for p in err.get("loc", ()) if p not in ("body", "query")]
        field = loc[0] if loc else "_form"
        out.setdefault(field, _message(err, field))
    return out


def install_validation_handler(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def _handler(_request: Request, exc: RequestValidationError):
        errors = exc.errors()
        body = {"detail": jsonable_encoder(errors, custom_encoder={Exception: str}), "errors": friendly_errors(errors), "message": GENERIC}
        for item in body["detail"]:
            item.pop("input", None)            # never echo what the visitor sent
            item.pop("ctx", None)
        return JSONResponse(body, status_code=422)
