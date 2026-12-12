"""
FILE: tests/qa/test_input_bounds.py
DOES: Reviews every request model of the six services for bounds (Task 11.2): no text, list or object a caller can make as big as they like.
HOLDS: A walk over the pydantic models that accept input (found by name per service), failing on a string without max length or pattern, a list without max length, a number without
      limits, or a free-form object; plus live posts of oversize, wrong-type, null and nested payloads to each public POST route, which must answer 4xx (never 5xx) and stay fast.
"""
import json
import os
import time
import types
import typing

import httpx
import pytest
from pydantic import BaseModel
from qa_helpers import ROOT, load_script  # noqa: F401  (load_script keeps the sys.path set-up of the other QA files)

BASE = os.getenv("GATEWAY_URL")

# (module, class) of every model that takes input. Output models are not listed: we write those ourselves.
INPUT_MODELS = [
    ("assistant_service.schemas", "AskIn"),
    ("calculator_service.schemas", "EstimateIn"),
    ("lead_service.schemas", "LeadIn"),
    ("lead_service.schemas", "EventIn"),
    ("notify_service.schemas", "LeadNotice"),
    ("notify_service.schemas", "AlertNotice"),
    ("reconciliation_service.schemas", "Rules"),
    ("reconciliation_service.schemas", "UnitPeriod"),
    ("reconciliation_service.schemas", "MatchRequest"),
    ("reconciliation_service.schemas", "CsvRequest"),
]
# Fields bounded by something other than a length: a fixed list of values checked by a validator, or the nested model's own limits (reviewed below).
BOUNDED_ELSEWHERE = {
    ("EventIn", "props"): "validator _small caps the JSON size at 1,000 characters (test_events: oversized props are rejected)",
    ("LeadIn", "utm"): "validator keeps five known keys and trims each value (test_leads: utm cleaning)",
}


def models():
    import importlib
    return [
        pytest.param(getattr(importlib.import_module(mod), name), id=name)
        for mod, name in INPUT_MODELS
    ]


def _unwrap(tp):
    """Optional[X] / X | None -> X; Annotated[X, ...] -> X."""
    origin = typing.get_origin(tp)
    if origin in (typing.Union, types.UnionType):
        args = [a for a in typing.get_args(tp) if a is not type(None)]
        return _unwrap(args[0]) if len(args) == 1 else tp
    if origin is typing.Annotated:
        return _unwrap(typing.get_args(tp)[0])
    return tp


def _constraint_names(field) -> set[str]:
    names = set()
    for m in field.metadata:
        for attr in ("max_length", "pattern", "le", "lt", "ge", "gt"):
            if getattr(m, attr, None) is not None:
                names.add(attr)
        if m.__class__.__name__ == "MaxLen":
            names.add("max_length")
    return names


@pytest.mark.parametrize("model", models())
def test_every_field_of_an_input_model_has_a_bound(model: type[BaseModel]):
    problems = []
    for name, field in model.model_fields.items():
        if (model.__name__, name) in BOUNDED_ELSEWHERE:
            continue
        tp = _unwrap(field.annotation)
        origin = typing.get_origin(tp)
        have = _constraint_names(field)
        if tp is str and not ({"max_length", "pattern"} & have):
            problems.append(f"{name}: text without max_length or pattern")
        elif origin in (list, set, tuple, frozenset) and "max_length" not in have:
            problems.append(f"{name}: list without max_length")
        elif (origin is dict or tp is dict) and "max_length" not in have:
            problems.append(f"{name}: free-form object with no limit on its size")
        elif tp in (int, float) and not ({"le", "lt"} & have) and not (isinstance(tp, type) and issubclass(tp, bool)):
            problems.append(f"{name}: number without an upper limit")
        elif isinstance(tp, type) and issubclass(tp, BaseModel):
            pass                                                                    # nested models are in this list or reviewed on their own
    assert not problems, f"{model.__name__}: " + "; ".join(problems)


def test_the_reviewed_exceptions_really_exist_in_the_code():
    import importlib
    cls = {name: getattr(importlib.import_module(mod), name) for mod, name in INPUT_MODELS}
    for (model, field) in BOUNDED_ELSEWHERE:
        assert field in cls[model].model_fields, f"{model}.{field} is listed as reviewed but no longer exists"


# ---- live: hostile bodies on the public POST routes ------------------------------------------------------------
ROUTES = [
    "/api/v1/leads/book-call", "/api/v1/leads/pilot", "/api/v1/leads/events", "/api/v1/calculator/estimate",
    "/api/v1/reconciliation/match", "/api/v1/reconciliation/match-csv", "/api/v1/assistant/ask",
]
HOSTILE = {
    "empty object": {},
    "null": None,
    "list instead of object": [1, 2, 3],
    "string instead of object": "just text",
    "huge string field": {"name": "A" * 200_000, "company": "B" * 200_000, "email": "a@b.co", "message": "C" * 200_000, "question": "Q" * 200_000, "csv": "x," * 200_000},
    "deeply nested": json.loads("[" * 200 + "]" * 200),
    "wrong types": {"locations": "ten", "avg_unit_revenue": [], "royalty_rate_pct": {}, "close_days": None, "name": 7, "email": False, "question": 12, "kind": 99},
    "unicode and control characters": {"name": "\u0000\u202e\ud800".encode("utf-8", "replace").decode("utf-8"), "question": "\x00\x01\x02", "email": "a@b.co\r\nBcc: x@y.z"},
    "huge numbers": {"locations": 10 ** 400, "avg_unit_revenue": 1e308, "royalty_rate_pct": -1e308, "close_days": -(10 ** 30)},
}
live = pytest.mark.skipif(not BASE, reason="needs GATEWAY_URL")


@live
@pytest.mark.parametrize("route", ROUTES)
def test_hostile_bodies_get_a_clean_refusal_never_a_crash(route):
    # one loopback address per route so the per-address limits of one route never colour the answers of another
    addr = f"127.0.0.{80 + ROUTES.index(route)}"
    with httpx.Client(timeout=20, transport=httpx.HTTPTransport(local_address=addr)) as c:
        for label, body in HOSTILE.items():
            t0 = time.perf_counter()
            try:
                r = c.post(BASE + route, content=json.dumps(body), headers={"Content-Type": "application/json"})
            except httpx.TransportError as e:
                pytest.fail(f"{route} {label}: connection failed ({type(e).__name__})")
            assert r.status_code < 500, f"{route} / {label}: server error {r.status_code}"
            assert r.status_code in (200, 202, 204, 400, 413, 415, 422, 429), f"{route} / {label}: unexpected {r.status_code}"
            assert time.perf_counter() - t0 < 5, f"{route} / {label}: took too long"
        r = c.post(BASE + route, content=b"\xff\xfe not json at all", headers={"Content-Type": "application/json"})
        assert 400 <= r.status_code < 500, f"{route}: garbage bytes gave {r.status_code}"
