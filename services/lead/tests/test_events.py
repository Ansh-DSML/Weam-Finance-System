"""
FILE: services/lead/tests/test_events.py
DOES: Tests the tracking-event path of the lead service: validation, buffered batch writes, bounds, shutdown flush, funnel.
HOLDS: Allow-listed names, anonymous session id rules, one INSERT per batch, drop accounting, a failing database losing nothing, lifespan flush,
      funnel semantics (a session counts only if it did every earlier step), admin protection.
"""
import pytest
from fastapi.testclient import TestClient
from lead_service.config import Settings
from lead_service.events import EventBuffer, funnel
from lead_service.main import build_app
from lead_service.models import Base, Event
from sqlalchemy import event as sa_event
from sqlalchemy import func, select
from sqlalchemy.orm import sessionmaker
from weam_common.db import make_engine

KEY = {"X-Internal-Key": "k"}


def settings(**kw):
    return Settings(database_url="sqlite://", notify_url="", internal_api_key="k", events_flush_seconds=0, **kw)


def post(client, name, sid="abcdef123456", path="/", **props):
    return client.post("/api/v1/leads/events", json={"name": name, "path": path, "sid": sid, "props": props})


def count(app):
    with app.state.events.session_factory() as s:
        return s.scalar(select(func.count()).select_from(Event))


@pytest.fixture()
def client():
    app = build_app(settings())
    return TestClient(app)


def test_only_known_event_names_are_accepted(client):
    assert post(client, "hero_view").status_code == 204
    for bad in ("made_up_event", "BAD NAME", "x", "a" * 41):
        assert post(client, bad).status_code == 422, bad


@pytest.mark.parametrize("sid,ok", [("abcdef12", True), ("A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6", True), ("short", False), ("has space here", False),
                                   ("a" * 33, False), ("semi;colon1234", False)])
def test_session_id_is_anonymous_alphanumeric_only(client, sid, ok):
    assert (post(client, "hero_view", sid=sid).status_code == 204) is ok


def test_sid_is_optional(client):
    assert client.post("/api/v1/leads/events", json={"name": "cta_click", "path": "/"}).status_code == 204


def test_oversized_props_are_rejected(client):
    assert post(client, "cta_click", blob="x" * 1200).status_code == 422


def test_events_are_stored_with_their_session(client):
    post(client, "connect_click", sid="sess0001abc", cta="book")
    with client.app.state.events.session_factory() as s:
        row = s.scalars(select(Event)).one()
    assert (row.name, row.sid, row.props) == ("connect_click", "sess0001abc", {"cta": "book"})


def _buffer(batch=200, maxlen=20000):
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    return EventBuffer(sessionmaker(engine, expire_on_commit=False), flush_seconds=1, batch_size=batch, max_buffer=maxlen), engine


def test_a_thousand_events_cost_a_handful_of_statements_not_a_thousand_commits():
    buf, engine = _buffer(batch=250)
    commits = []
    sa_event.listen(engine, "commit", lambda conn: commits.append(1))
    for i in range(1000):
        buf.add({"name": "hero_view", "path": "/", "props": {}, "sid": f"s{i:08d}"})
    buf.flush()
    assert buf.written == 1000 and buf.pending == 0
    assert len(commits) == 4, "1000 events at batch 250 = 4 commits"


def test_nothing_is_written_until_the_batch_fills_or_the_timer_flushes():
    buf, _ = _buffer(batch=10)
    for _ in range(9):
        buf.add({"name": "hero_view", "path": "/", "props": {}, "sid": None})
    assert buf.written == 0 and buf.pending == 9
    buf.add({"name": "hero_view", "path": "/", "props": {}, "sid": None})
    assert buf.written == 10 and buf.pending == 0


def test_buffer_is_bounded_and_counts_what_it_drops():
    buf, _ = _buffer(batch=10_000, maxlen=50)
    for _ in range(80):
        buf.add({"name": "hero_view", "path": "/", "props": {}, "sid": None})
    assert buf.pending == 50 and buf.dropped == 30
    assert buf.stats()["dropped"] == 30


def test_a_failing_database_loses_nothing_and_recovers():
    buf, _ = _buffer(batch=10_000)
    for i in range(20):
        buf.add({"name": "hero_view", "path": "/", "props": {}, "sid": f"s{i:08d}"})
    good = buf.session_factory

    def broken():
        raise RuntimeError("db down")

    buf.session_factory = broken
    assert buf.flush() == 0 and buf.pending == 20 and buf.failed == 1
    buf.session_factory = good
    assert buf.flush() == 20 and buf.pending == 0
    with good() as s:
        assert s.scalar(select(func.count()).select_from(Event)) == 20


def test_pending_events_are_flushed_when_the_service_stops():
    app = build_app(Settings(database_url="sqlite://", notify_url="", internal_api_key="k", events_flush_seconds=60))
    with TestClient(app) as c:                                  # entering runs startup, leaving runs shutdown
        for i in range(30):
            post(c, "hero_view", sid=f"sess{i:08d}")
        assert app.state.events.pending == 30 and count(app) == 0, "buffered, not written per request"
    assert count(app) == 30, "shutdown must flush what is waiting"


def test_the_background_flusher_writes_without_a_request():
    import time
    app = build_app(Settings(database_url="sqlite://", notify_url="", internal_api_key="k", events_flush_seconds=0.1))
    with TestClient(app) as c:
        post(c, "hero_view")
        time.sleep(0.6)
        assert count(app) == 1 and app.state.events.pending == 0


def test_funnel_counts_a_session_only_if_it_did_every_earlier_step(client):
    A, B, C, D = "sessionaaaa", "sessionbbbb", "sessioncccc", "sessiondddd"
    for sid, steps in {A: ["hero_view", "connect_click", "hero_complete", "cta_click", "lead_submitted"], B: ["hero_view", "connect_click", "hero_complete"],
                       C: ["hero_view", "connect_click"], D: ["hero_view", "hero_complete"]}.items():
        for s in steps:
            post(client, s, sid=sid)
    post(client, "lead_submitted", sid="sessionzzzz")                # skipped everything before: counted as "any order" only
    r = client.get("/api/v1/leads/admin/funnel", headers=KEY).json()
    got = {s["step"]: (s["sessions"], s["any_order"]) for s in r["steps"]}
    assert got == {"hero_view": (4, 4), "connect_click": (3, 3), "hero_complete": (2, 3), "cta_click": (1, 1), "lead_submitted": (1, 2)}
    pct = {s["step"]: s["of_previous_pct"] for s in r["steps"]}
    assert pct["hero_view"] is None and pct["connect_click"] == 75.0 and pct["hero_complete"] == 66.7 and pct["cta_click"] == 50.0


def test_funnel_ignores_events_without_a_session_and_old_events(client):
    post(client, "hero_view", sid="sessionaaaa")
    client.post("/api/v1/leads/events", json={"name": "hero_view", "path": "/"})
    app = client.app
    with app.state.events.session_factory() as s:
        from datetime import UTC, datetime, timedelta
        s.add(Event(name="hero_view", path="/", props={}, sid="sessionold1", created_at=datetime.now(UTC) - timedelta(days=30)))
        s.commit()
    assert funnel(app.state.events.session_factory, 7)["steps"][0]["sessions"] == 1
    assert funnel(app.state.events.session_factory, 60)["steps"][0]["sessions"] == 2


def test_funnel_and_stats_need_the_internal_key(client):
    for path in ("/api/v1/leads/admin/funnel", "/api/v1/leads/admin/event-stats", "/api/v1/leads/admin/event-counts"):
        assert client.get(path).status_code == 401
        assert client.get(path, headers={"X-Internal-Key": "wrong"}).status_code == 401
        assert client.get(path, headers=KEY).status_code == 200
    assert client.get("/api/v1/leads/admin/funnel?days=0", headers=KEY).status_code == 422
    assert client.get("/api/v1/leads/admin/funnel?days=500", headers=KEY).status_code == 422


def test_event_counts_show_events_and_distinct_visitors_per_name_including_the_calculator_event(client):
    calc = dict(locations=120, avg_unit_revenue=900000, royalty_rate_pct=6, close_days=20, path="overlay", cta="pilot")
    for sid in ("sessionaaaa", "sessionaaaa", "sessionbbbb"):
        assert post(client, "calc_used", sid=sid, **calc).status_code == 204
    post(client, "hero_view", sid="sessionaaaa")
    r = client.get("/api/v1/leads/admin/event-counts", headers=KEY).json()
    assert r["days"] == 7 and r["events"]["calc_used"] == {"count": 3, "sessions": 2} and r["events"]["hero_view"] == {"count": 1, "sessions": 1}
    assert client.get("/api/v1/leads/admin/event-counts?days=0", headers=KEY).status_code == 422
