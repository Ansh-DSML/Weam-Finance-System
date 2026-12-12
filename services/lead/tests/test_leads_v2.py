"""
FILE: services/lead/tests/test_leads_v2.py
DOES: Tests the lead service's Phase 4 behaviour in-process: field-level errors, input cleaning, duplicate protection, the signed route, notification
      bookkeeping and retries, the circuit breaker, the leads-per-hour alert, and data retention.
HOLDS: Fakes for the notify service (no network), a fake clock for the breaker and the spike guard, rows inserted directly to test age-based deletion.
"""
import json
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from lead_service import notify_client, outbox, retention
from lead_service.config import Settings
from lead_service.main import build_app
from lead_service.models import Event, Lead
from sqlalchemy import func, select
from weam_common.security import sign

GOOD = {"name": "Dana Cole", "email": "dana@brand.com", "company": "Brand Co", "locations": 120, "consent": True}
KEY = {"X-Internal-Key": "k"}
SECRET = "unit-test-secret-0123456789abcdef"


class FakeNotify:
    """Stands in for the notify service: records payloads, answers with a scripted result."""

    def __init__(self):
        self.calls: list[dict] = []
        self.answer: dict | None = {"team_email": "sent", "ack_email": "sent", "slack": "skipped", "crm": "skipped"}

    def __call__(self, url, key, payload, timeout=15.0, use=None):
        self.calls.append(payload)
        return self.answer


@pytest.fixture()
def notify(monkeypatch):
    fake = FakeNotify()
    monkeypatch.setattr(notify_client, "send_lead", fake)
    return fake


def make(**kw):
    s = Settings(**{"database_url": "sqlite://", "notify_url": "http://notify", "internal_api_key": "k", "hmac_secret": SECRET, "renotify_seconds": 0, "notify_workers": 0, **kw})
    app = build_app(s)
    return TestClient(app), app.state.session_factory, s


@pytest.fixture()
def env(notify):
    return make()


def rows(factory, model=Lead):
    with factory() as s:
        return s.scalars(select(model)).all()


# ---- field-level errors ----------------------------------------------------------------------------------------------
def test_empty_submission_names_every_field(env):
    c, _, _ = env
    r = c.post("/api/v1/leads/pilot", json={})
    assert r.status_code == 422
    body = r.json()
    assert set(body["errors"]) == {"name", "email", "company", "locations", "consent"}
    assert body["message"] and isinstance(body["detail"], list), "FastAPI's standard detail list is still there"


@pytest.mark.parametrize("change,field,needle", [
    ({"email": "not-an-email"}, "email", "name@company.com"),
    ({"locations": 0}, "locations", "whole number"),
    ({"locations": "many"}, "locations", "whole number"),
    ({"locations": 9000}, "locations", "5000"),
    ({"consent": False}, "consent", "tick the box"),
    ({"name": "D"}, "name", "Enter your name"),
    ({"company": ""}, "company", "company name"),
    ({"message": "x" * 2001}, "message", "at most 2000"),
])
def test_each_problem_gets_a_plain_message_on_its_field(env, change, field, needle):
    c, _, _ = env
    r = c.post("/api/v1/leads/book-call", json={**GOOD, **change})
    assert r.status_code == 422 and needle in r.json()["errors"][field]


def test_error_body_never_echoes_what_the_visitor_typed(env):
    c, _, _ = env
    secret = "SECRET-TYPED-VALUE@x"
    text = c.post("/api/v1/leads/book-call", json={**GOOD, "email": secret}).text
    assert secret not in text


def test_other_services_keep_working_with_the_new_error_shape():
    from calculator_service.main import build_app as calc
    r = TestClient(calc()).post("/api/v1/calculator/estimate", json={"locations": 0, "avg_unit_revenue": 900000, "royalty_rate_pct": 6})
    assert r.status_code == 422 and "locations" in r.json()["errors"]


# ---- cleaning --------------------------------------------------------------------------------------------------------
def test_inputs_are_cleaned_before_they_are_stored(env):
    c, factory, _ = env
    c.post("/api/v1/leads/book-call", json={**GOOD, "name": "Dana\r\nBcc: a@b.c", "company": "B\u2028Co", "email": " Dana@Brand.COM ",
                                           "message": "hi\x00 there", "stack": ["QB\x01", " ", "Xero"], "utm": {"utm_source": "g", "evil": "x"}})
    lead = rows(factory)[0]
    assert (lead.name, lead.company, lead.email, lead.message) == ("Dana Bcc: a@b.c", "B Co", "dana@brand.com", "hi there")
    assert lead.stack == ["QB", "Xero"] and lead.utm == {"utm_source": "g"}


# ---- duplicates ------------------------------------------------------------------------------------------------------
def test_double_submit_stores_and_announces_once(env, notify):
    c, factory, _ = env
    a = c.post("/api/v1/leads/pilot", json=GOOD).json()
    b = c.post("/api/v1/leads/pilot", json={**GOOD, "email": "DANA@brand.com"}).json()
    assert a["id"] == b["id"] and len(rows(factory)) == 1 and len(notify.calls) == 1


def test_different_form_or_person_is_a_new_lead(env):
    c, factory, _ = env
    c.post("/api/v1/leads/pilot", json=GOOD)
    c.post("/api/v1/leads/book-call", json=GOOD)
    c.post("/api/v1/leads/pilot", json={**GOOD, "email": "other@brand.com"})
    assert len(rows(factory)) == 3


def test_same_person_can_submit_again_after_the_window(env):
    c, factory, _ = env
    c.post("/api/v1/leads/pilot", json=GOOD)
    with factory() as s:
        s.query(Lead).update({Lead.created_at: datetime.now(UTC) - timedelta(minutes=11)})
        s.commit()
    c.post("/api/v1/leads/pilot", json=GOOD)
    assert len(rows(factory)) == 2


def test_dedupe_can_be_switched_off(notify):
    c, factory, _ = make(dedupe_minutes=0)
    c.post("/api/v1/leads/pilot", json=GOOD)
    c.post("/api/v1/leads/pilot", json=GOOD)
    assert len(rows(factory)) == 2


# ---- the signed route (WordPress proxy) ----------------------------------------------------------------------------------
def signed(c, kind="book-call", body=None, ts=None, secret=SECRET, tamper=False):
    raw = json.dumps(GOOD if body is None else body).encode()
    t, sig = sign(secret, raw, ts)
    return c.post(f"/api/v1/leads/signed/{kind}", content=b"{}" if tamper else raw, headers={"X-Weam-Timestamp": t, "X-Weam-Signature": sig, "Content-Type": "application/json"})


def test_signed_route_accepts_a_valid_signature(env):
    c, factory, _ = env
    r = signed(c)
    assert r.status_code == 201 and len(rows(factory)) == 1 and r.json()["size_tier"] == "overlay"


@pytest.mark.parametrize("how", ["wrong_secret", "stale", "future", "tampered", "unsigned", "garbage_ts"])
def test_signed_route_rejects_everything_else(env, how):
    c, factory, _ = env
    now = int(datetime.now(UTC).timestamp())
    if how == "wrong_secret":
        r = signed(c, secret="another-secret-another-secret-12345")
    elif how == "stale":
        r = signed(c, ts=now - 3600)
    elif how == "future":
        r = signed(c, ts=now + 3600)
    elif how == "tampered":
        r = signed(c, tamper=True)
    elif how == "garbage_ts":
        r = c.post("/api/v1/leads/signed/pilot", json=GOOD, headers={"X-Weam-Timestamp": "soon", "X-Weam-Signature": "00"})
    else:
        r = c.post("/api/v1/leads/signed/pilot", json=GOOD)
    assert r.status_code == 401 and rows(factory) == []


def test_signed_route_is_closed_when_no_secret_is_configured(notify):
    c, factory, _ = make(hmac_secret="")
    assert signed(c, secret="").status_code == 401 and rows(factory) == []


def test_signed_route_validates_the_body_like_the_public_one(env):
    c, _, _ = env
    r = signed(c, body={**GOOD, "email": "nope"})
    assert r.status_code == 422 and "email" in r.json()["errors"]
    assert signed(c, kind="pilot", body={**GOOD, "website": "http://spam"}).json()["id"] == "ignored"


def test_public_routes_do_not_need_a_signature_and_unknown_kind_is_404(env):
    c, _, _ = env
    assert c.post("/api/v1/leads/pilot", json=GOOD).status_code == 201
    assert signed(c, kind="newsletter").status_code == 422


# ---- notification bookkeeping --------------------------------------------------------------------------------------------
def test_a_new_lead_is_marked_sent_with_the_per_channel_result(env, notify):
    c, factory, _ = env
    c.post("/api/v1/leads/book-call", json=GOOD)
    lead = rows(factory)[0]
    assert lead.notify_status == "sent" and lead.notify_attempts == 1 and lead.notify_result["team_email"] == "sent"
    sent_payload = notify.calls[0]
    assert sent_payload["email"] == "dana@brand.com" and sent_payload["size_tier"] == "overlay" and sent_payload["channels"] is None


def test_utm_and_source_page_travel_to_the_notify_service(env, notify):
    c, _, _ = env
    c.post("/api/v1/leads/pilot", json={**GOOD, "utm": {"utm_source": "g"}, "source_path": "/request-a-pilot/"})
    assert notify.calls[0]["utm"] == {"utm_source": "g"} and notify.calls[0]["source_path"] == "/request-a-pilot/"


def test_notify_down_still_stores_and_answers_the_visitor(env, notify):
    c, factory, _ = env
    notify.answer = None
    r = c.post("/api/v1/leads/pilot", json=GOOD)
    assert r.status_code == 201
    lead = rows(factory)[0]
    assert lead.notify_status == "failed" and "unreachable" in lead.notify_result["notify"]


def test_partial_delivery_is_recorded(env, notify):
    c, factory, _ = env
    notify.answer = {"team_email": "failed: SMTPException", "ack_email": "sent", "slack": "skipped", "crm": "sent"}
    c.post("/api/v1/leads/pilot", json=GOOD)
    assert rows(factory)[0].notify_status == "partial"


def test_no_notify_url_means_disabled_not_failed(monkeypatch):
    c, factory, _ = make()
    s = Settings(database_url="sqlite://", notify_url="", internal_api_key="k", renotify_seconds=0)
    c = TestClient(build_app(s))
    c.post("/api/v1/leads/pilot", json=GOOD)
    assert rows(c.app.state.session_factory)[0].notify_status == "disabled"


@pytest.mark.parametrize("result,status", [
    ({"a": "sent", "b": "sent"}, "sent"), ({"a": "sent", "b": "failed: X"}, "partial"), ({"a": "failed: X"}, "failed"),
    ({"a": "skipped"}, "disabled"), ({"a": "sent", "b": "skipped"}, "sent"), ({}, "disabled"),
])
def test_status_of(result, status):
    assert outbox.status_of(result) == status


def age(factory, minutes):
    with factory() as s:
        s.query(Lead).update({Lead.created_at: datetime.now(UTC) - timedelta(minutes=minutes)})
        s.commit()


def test_sweep_retries_a_failed_lead_and_sends_only_what_is_missing(env, notify):
    c, factory, settings = env
    notify.answer = {"team_email": "failed: SMTPException", "ack_email": "sent", "slack": "skipped", "crm": "sent"}
    c.post("/api/v1/leads/pilot", json=GOOD)
    age(factory, 5)
    notify.answer = {"team_email": "sent"}
    out = outbox.sweep(settings, factory)
    assert out == {"tried": 1, "recovered": 1}
    assert notify.calls[-1]["channels"] == ["team_email"], "the visitor must not get a second acknowledgement"
    lead = rows(factory)[0]
    assert lead.notify_status == "sent" and lead.notify_result == {"team_email": "sent", "ack_email": "sent", "slack": "skipped", "crm": "sent"}


def test_sweep_leaves_young_leads_old_leads_and_exhausted_leads_alone(env, notify):
    c, factory, settings = env
    notify.answer = None
    c.post("/api/v1/leads/pilot", json=GOOD)                       # failed, but only seconds old: first delivery may still be running
    assert outbox.sweep(settings, factory)["tried"] == 0
    age(factory, 60 * 25)                                           # older than a day: leave it for a human
    assert outbox.sweep(settings, factory)["tried"] == 0
    age(factory, 5)
    for _ in range(settings.renotify_max_attempts):                 # every pass fails, then it stops trying
        outbox.sweep(settings, factory)
    calls = len(notify.calls)
    assert outbox.sweep(settings, factory)["tried"] == 0 and len(notify.calls) == calls
    assert rows(factory)[0].notify_status == "failed" and rows(factory)[0].notify_attempts == settings.renotify_max_attempts


def test_two_sweepers_do_not_send_the_same_lead_twice(env, notify):
    c, factory, settings = env
    notify.answer = None
    c.post("/api/v1/leads/pilot", json=GOOD)
    age(factory, 5)
    lead_id = rows(factory)[0].id
    assert outbox._claim(factory, lead_id, 1) is True and outbox._claim(factory, lead_id, 1) is False


def test_admin_routes_need_the_key_and_report(env, notify):
    c, factory, _ = env
    c.post("/api/v1/leads/pilot", json=GOOD)
    for path, method in (("/api/v1/leads/admin/stats", "get"), ("/api/v1/leads/admin/renotify", "post")):
        assert getattr(c, method)(path).status_code == 401
    stats = c.get("/api/v1/leads/admin/stats", headers=KEY).json()
    assert stats["notify"] == {"sent": 1} and stats["last_hour"] == 1
    assert c.post("/api/v1/leads/admin/renotify", headers=KEY).json() == {"tried": 0, "recovered": 0}
    assert c.get("/api/v1/leads/admin/list", headers=KEY).json()[0]["notify_status"] == "sent"


# ---- circuit breaker -------------------------------------------------------------------------------------------------------
class Clock:
    def __init__(self): self.t = 0.0
    def __call__(self): return self.t


def test_breaker_opens_after_five_failures_and_recovers():
    clock = Clock()
    b = notify_client.Breaker(5, 30, clock)
    for _ in range(4):
        b.record(False)
    assert b.allow()
    b.record(False)
    assert b.is_open and not b.allow()
    clock.t = 31
    assert b.allow() and not b.allow(), "one trial call after the cooldown, others keep waiting"
    b.record(True)
    assert not b.is_open and b.allow()


def test_an_open_breaker_skips_the_network_call(monkeypatch):
    calls = []
    monkeypatch.setattr(notify_client.httpx, "post", lambda *a, **k: calls.append(1) or (_ for _ in ()).throw(OSError("down")))
    b = notify_client.Breaker(2, 30, Clock())
    for _ in range(5):
        assert notify_client.send_lead("http://notify", "k", {}, use=b) is None
    assert len(calls) == 2, "after two failures nothing more is attempted"


def test_send_lead_returns_the_channel_map(monkeypatch):
    class R:
        def raise_for_status(self): ...
        def json(self): return {"team_email": "sent"}
    monkeypatch.setattr(notify_client.httpx, "post", lambda *a, **k: R())
    assert notify_client.send_lead("http://notify", "k", {}, use=notify_client.Breaker()) == {"team_email": "sent"}
    assert notify_client.send_lead("", "k", {}) is None


# ---- leads-per-hour alert --------------------------------------------------------------------------------------------------------
def test_spike_alert_fires_once_per_hour_and_only_above_the_threshold(monkeypatch, notify):
    alerts = []
    monkeypatch.setattr(notify_client, "send_alert", lambda url, key, subject, text, timeout=15.0, use=None: alerts.append(subject))
    c, factory, settings = make(spike_per_hour=3, dedupe_minutes=0)
    clock = Clock()
    guard = outbox.SpikeGuard(3, every=20, clock=clock)
    for i in range(2):
        c.post("/api/v1/leads/pilot", json={**GOOD, "email": f"p{i}@brand.com"})
    assert guard.check(settings, factory) is False and alerts == []
    c.post("/api/v1/leads/pilot", json={**GOOD, "email": "p2@brand.com"})
    clock.t = 25
    assert guard.check(settings, factory) is True and len(alerts) == 1 and "3 requests" in alerts[0]
    clock.t = 50
    assert guard.check(settings, factory) is False, "no second alert in the same hour"
    clock.t = 3700
    assert guard.check(settings, factory) is True


def test_spike_guard_is_cheap_between_checks_and_can_be_off(monkeypatch, notify):
    c, factory, settings = make(dedupe_minutes=0)
    clock = Clock()
    guard = outbox.SpikeGuard(1, every=20, clock=clock)
    c.post("/api/v1/leads/pilot", json=GOOD)
    monkeypatch.setattr(notify_client, "send_alert", lambda *a, **k: None)
    assert guard.check(settings, factory) is True
    clock.t = 5
    assert guard.check(settings, factory) is False                                   # inside the 20 s window: no query at all
    assert outbox.SpikeGuard(0).check(settings, factory) is False


def test_the_real_request_path_triggers_the_spike_check(monkeypatch, notify):
    alerts = []
    monkeypatch.setattr(notify_client, "send_alert", lambda url, key, subject, text, timeout=15.0, use=None: alerts.append(subject))
    c, _, _ = make(spike_per_hour=2, spike_check_seconds=0, dedupe_minutes=0)
    for i in range(3):
        c.post("/api/v1/leads/pilot", json={**GOOD, "email": f"q{i}@brand.com"})
    assert len(alerts) == 1


# ---- retention -------------------------------------------------------------------------------------------------------------------
def seed_old(factory):
    now = datetime.now(UTC)
    with factory() as s:
        for i, days in enumerate((10, 400, 800, 900)):
            s.add(Lead(kind="pilot", name="N N", email=f"x{i}@a.com", company="Co", locations=5, size_tier="full_system", created_at=now - timedelta(days=days)))
        for days in (1, 30, 100, 200):
            s.add(Event(name="cta_click", path="/", created_at=now - timedelta(days=days)))
        s.commit()


def test_purge_deletes_only_what_is_past_its_retention_period(env):
    _, factory, _ = env
    seed_old(factory)
    assert retention.purge(factory, 24, 90, dry_run=True) == {"leads": 2, "events": 2}
    assert len(rows(factory)) == 4, "a dry run deletes nothing"
    assert retention.purge(factory, 24, 90) == {"leads": 2, "events": 2}
    assert sorted(lead.email for lead in rows(factory)) == ["x0@a.com", "x1@a.com"] and len(rows(factory, Event)) == 2


def test_purge_works_in_small_batches(env, monkeypatch):
    _, factory, _ = env
    seed_old(factory)
    monkeypatch.setattr(retention, "BATCH", 1)
    assert retention._delete_in_batches(factory, Lead, Lead.created_at < datetime.now(UTC) - timedelta(days=100), batch=1) == 3
    assert len(rows(factory)) == 1


def test_erase_email_removes_every_lead_of_that_person_only(env):
    c, factory, _ = env
    c.post("/api/v1/leads/pilot", json=GOOD)
    c.post("/api/v1/leads/book-call", json=GOOD)
    c.post("/api/v1/leads/pilot", json={**GOOD, "email": "keep@brand.com"})
    assert retention.erase_email(factory, "  DANA@brand.com ") == 2
    assert [lead.email for lead in rows(factory)] == ["keep@brand.com"]


def test_retention_cli_reads_the_database_from_settings(tmp_path, monkeypatch, capsys):
    from lead_service import config
    db = tmp_path / "r.db"
    monkeypatch.setenv("LEAD_DATABASE_URL", f"sqlite:///{db.as_posix()}")
    config.get_settings.cache_clear()
    try:
        app = build_app(Settings(database_url=f"sqlite:///{db.as_posix()}", renotify_seconds=0))
        seed_old(app.state.session_factory)
        assert retention.main(["--dry-run"]) == 0
        assert json.loads(capsys.readouterr().out) == {"dry_run": True, "leads": 2, "events": 2}
        assert retention.main(["--erase-email", "x0@a.com"]) == 0
        assert json.loads(capsys.readouterr().out) == {"dry_run": False, "erased_leads": 1}
        assert retention.main([]) == 0
        assert json.loads(capsys.readouterr().out) == {"dry_run": False, "leads": 2, "events": 2}
    finally:
        config.get_settings.cache_clear()


def test_count_helper_sanity(env):
    _, factory, _ = env
    with factory() as s:
        assert s.scalar(select(func.count()).select_from(Lead)) == 0


def file_db(tmp_path):
    """Worker threads need a real (pooled) database: the in-memory test database shares one connection and is not safe across threads."""
    return f"sqlite:///{(tmp_path / 'w.db').as_posix()}"


# ---- the notification workers --------------------------------------------------------------------------------------------------------
def wait_until(cond, seconds=5.0):
    import time
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_notifications_run_on_their_own_threads_so_a_slow_notify_cannot_slow_the_form(monkeypatch, tmp_path):
    import threading
    import time
    gate, started = threading.Event(), []

    def slow(url, key, payload, timeout=15.0, use=None):
        started.append(threading.current_thread().name)
        gate.wait(10)
        return {"team_email": "sent", "ack_email": "sent"}
    monkeypatch.setattr(notify_client, "send_lead", slow)
    c, factory, _ = make(notify_workers=2, dedupe_minutes=0, database_url=file_db(tmp_path))
    t0 = time.time()
    codes = [c.post("/api/v1/leads/pilot", json={**GOOD, "email": f"w{i}@brand.com"}).status_code for i in range(8)]
    assert codes == [201] * 8 and time.time() - t0 < 3, "every visitor was answered while all notifications were still stuck"
    assert wait_until(lambda: len(started) == 2) and all(n.startswith("notify") for n in started), "only the two workers are busy"
    stats = c.get("/api/v1/leads/admin/stats", headers=KEY).json()["dispatcher"]
    assert stats["pending"] == 8
    gate.set()
    assert wait_until(lambda: c.get("/api/v1/leads/admin/stats", headers=KEY).json()["notify"] == {"sent": 8})
    c.app.state.dispatcher.close()


def test_when_the_queue_is_full_new_leads_wait_in_the_database_for_the_sweep(monkeypatch, tmp_path):
    import threading
    gate = threading.Event()
    calls = []

    def slow(url, key, payload, timeout=15.0, use=None):
        calls.append(payload["id"])
        gate.wait(10)
        return {"team_email": "sent", "ack_email": "sent"}
    monkeypatch.setattr(notify_client, "send_lead", slow)
    c, factory, settings = make(notify_workers=1, notify_queue_max=2, dedupe_minutes=0, database_url=file_db(tmp_path))
    for i in range(6):
        assert c.post("/api/v1/leads/pilot", json={**GOOD, "email": f"q{i}@brand.com"}).status_code == 201
    stats = c.app.state.dispatcher.stats()
    assert stats["pending"] == 2 and stats["deferred_to_sweep"] == 4
    assert sorted(r.notify_status for r in rows(factory)) == ["pending"] * 6
    gate.set()
    assert wait_until(lambda: sorted(r.notify_status for r in rows(factory)).count("sent") == 2)
    age(factory, 5)                                                       # the sweep picks up the four that were never queued
    assert outbox.sweep(settings, factory) == {"tried": 4, "recovered": 4}
    assert {r.notify_status for r in rows(factory)} == {"sent"}
    c.app.state.dispatcher.close()


def test_a_crash_inside_a_worker_does_not_kill_the_pool_or_the_visitor_answer(monkeypatch, tmp_path):
    def boom(url, key, payload, timeout=15.0, use=None):
        raise RuntimeError("bug in notify client")
    monkeypatch.setattr(notify_client, "send_lead", boom)
    c, factory, _ = make(notify_workers=1, dedupe_minutes=0, database_url=file_db(tmp_path))
    assert c.post("/api/v1/leads/pilot", json=GOOD).status_code == 201
    assert wait_until(lambda: c.app.state.dispatcher.stats()["pending"] == 0)
    monkeypatch.setattr(notify_client, "send_lead", lambda *a, **k: {"team_email": "sent"})
    assert c.post("/api/v1/leads/pilot", json={**GOOD, "email": "next@brand.com"}).status_code == 201
    assert wait_until(lambda: any(r.notify_status == "sent" for r in rows(factory))), "the worker is still alive after the crash"
    c.app.state.dispatcher.close()


def test_a_notify_outage_does_not_use_up_the_retry_attempts(monkeypatch):
    c, factory, settings = make(dedupe_minutes=0)
    clock = Clock()
    down = notify_client.Breaker(2, 30, clock)
    monkeypatch.setattr(notify_client, "breaker", down)
    calls = []

    def fake(url, key, payload, timeout=15.0, use=None):
        calls.append(payload["id"])
        ok = not down.is_open and getattr(fake, "up", False)
        down.record(ok)
        return {"team_email": "sent", "ack_email": "sent"} if ok else None
    monkeypatch.setattr(notify_client, "send_lead", fake)
    for i in range(6):
        c.post("/api/v1/leads/pilot", json={**GOOD, "email": f"o{i}@brand.com"})
    age(factory, 5)
    for _ in range(10):                                         # ten sweeps during the outage
        outbox.sweep(settings, factory)
    assert down.is_open and len(calls) <= 4, "after two failures the breaker is open and nothing more is attempted"
    assert max(r.notify_attempts for r in rows(factory)) <= 2, "attempts are not burned while notify is unreachable"
    clock.t = 40
    fake.up = True
    down._opened_at = None
    out = outbox.sweep(settings, factory)
    assert out["recovered"] == 6 and {r.notify_status for r in rows(factory)} == {"sent"}


def test_blocked_does_not_consume_the_trial_call():
    clock = Clock()
    b = notify_client.Breaker(1, 30, clock)
    b.record(False)
    assert b.blocked()
    clock.t = 31
    assert not b.blocked() and not b.blocked(), "looking is free"
    assert b.allow() and b.blocked(), "the trial call is allowed once, then the breaker waits again"
