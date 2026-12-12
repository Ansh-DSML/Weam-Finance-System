"""
FILE: services/lead/tests/test_report.py
DOES: Tests the funnel report the team reads to judge the page (Task 10.4): hero completion, CTA split, form completion, calculator use.
HOLDS: Exact numbers from a small hand-made set of visitors, empty data giving None (never a fake 0), the row cap, the window, and the protected admin route.
"""
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from lead_service.config import Settings
from lead_service.events import report
from lead_service.main import build_app
from lead_service.models import Event

KEY = {"X-Internal-Key": "k"}


@pytest.fixture()
def app():
    return build_app(Settings(database_url="sqlite://", notify_url="", internal_api_key="k", events_flush_seconds=0))


def add(app, rows):
    with app.state.events.session_factory() as s:
        for name, sid, props, *age in rows:
            s.add(Event(name=name, path="/", sid=sid, props=props, created_at=datetime.now(UTC) - timedelta(days=age[0] if age else 0)))
        s.commit()


def test_no_data_gives_none_not_zero_percent(app):
    r = report(app.state.events.session_factory, 7)
    assert r["hero"] == {"viewed": 0, "completed": 0, "completion_rate_pct": None}
    assert r["cta_split"] == {"total_clicks": 0, "by_cta": {}}
    assert r["forms"]["completion_rate_pct"] is None and r["forms"]["cta_to_form_start_pct"] is None
    assert r["calculator"]["of_hero_viewers_pct"] is None and r["truncated"] is False


def test_the_four_numbers_from_ten_visitors(app):
    rows = []
    for i in range(10):                                   # ten visitors see the hero, four finish it
        rows.append(("hero_view", f"sess{i:08d}", {}))
    for i in range(4):
        rows.append(("hero_complete", f"sess{i:08d}", {}))
    rows += [("hero_complete", "stranger0001", {})]       # finished without a recorded view: not counted as a completion
    rows += [("cta_click", "sess00000000", {"cta": "book", "where": "hero"}), ("cta_click", "sess00000001", {"cta": "book", "where": "header"}), ("cta_click", "sess00000002", {"cta": "book", "where": "hero"}),
             ("cta_click", "sess00000003", {"cta": "pilot", "where": "final"})]
    rows += [("form_start", "sess00000000", {}), ("form_start", "sess00000001", {}), ("form_start", "sess00000002", {}), ("form_start", "sess00000003", {}),
             ("lead_submitted", "sess00000000", {}), ("lead_submitted", "sess00000001", {}), ("form_error", "sess00000002", {})]
    rows += [("calc_used", "sess00000004", {}), ("calc_used", "sess00000004", {}), ("calc_used", "sess00000005", {}), ("sandbox_run", "sess00000006", {})]
    add(app, rows)
    r = report(app.state.events.session_factory, 7)
    assert r["hero"] == {"viewed": 10, "completed": 4, "completion_rate_pct": 40.0}
    assert r["cta_split"]["total_clicks"] == 4
    assert r["cta_split"]["by_cta"]["book"] == {"clicks": 3, "share_pct": 75.0, "top_places": {"hero": 2, "header": 1}}
    assert r["cta_split"]["by_cta"]["pilot"]["share_pct"] == 25.0
    assert r["forms"] == {"started": 4, "submitted": 2, "completion_rate_pct": 50.0, "error_events": 1, "sessions_with_cta_click": 4, "cta_to_form_start_pct": 100.0}
    assert r["calculator"] == {"uses": 3, "sessions": 2, "of_hero_viewers_pct": 20.0, "sandbox_runs": 1, "assistant_questions": 0}


def test_events_outside_the_window_are_ignored(app):
    add(app, [("hero_view", "oldsession001", {}, 30), ("hero_view", "newsession001", {}, 1)])
    assert report(app.state.events.session_factory, 7)["hero"]["viewed"] == 1
    assert report(app.state.events.session_factory, 60)["hero"]["viewed"] == 2


def test_a_hostile_cta_label_cannot_bloat_the_report(app):
    add(app, [("cta_click", "sess00000001", {"cta": "x" * 500, "where": "y" * 500})])
    by = report(app.state.events.session_factory, 7)["cta_split"]["by_cta"]
    (name, entry), = by.items()
    assert len(name) == 20 and all(len(k) <= 40 for k in entry["top_places"])


def test_the_row_cap_is_reported_so_a_lower_bound_is_never_mistaken_for_a_total(app):
    add(app, [("hero_view", f"sess{i:08d}", {}) for i in range(30)])
    r = report(app.state.events.session_factory, 7, max_rows=20)
    assert r["truncated"] is True and r["hero"]["viewed"] == 20


def test_the_report_route_needs_the_internal_key(app):
    c = TestClient(app)
    assert c.get("/api/v1/leads/admin/report").status_code == 401
    r = c.get("/api/v1/leads/admin/report?days=30", headers=KEY)
    assert r.status_code == 200 and r.json()["days"] == 30
    assert c.get("/api/v1/leads/admin/report?days=0", headers=KEY).status_code == 422
    assert c.get("/api/v1/leads/admin/report?days=91", headers=KEY).status_code == 422
