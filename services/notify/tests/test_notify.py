"""
FILE: services/notify/tests/test_notify.py
DOES: Tests the notify service with fakes instead of real SMTP, Slack and CRM.
HOLDS: Auth, both emails, per-channel failure isolation, routing by size tier, header-injection and Slack-markup safety, Reply-To, the HubSpot upsert (body,
      retries, no retry on 4xx), partial retry by channel, booking link in the acknowledgement, and the team alert.
"""
import json
import smtplib

import httpx
import pytest
from fastapi.testclient import TestClient
from notify_service import crm, mailer
from notify_service.config import Settings
from notify_service.main import build_app
from tenacity import wait_none

PAYLOAD = {"id": "1", "kind": "pilot", "name": "Dana", "email": "dana@brand.com", "company": "Brand Co",
           "locations": 120, "size_tier": "overlay", "stack": ["QuickBooks"]}
KEY = {"X-Internal-Key": "k"}


def client(**kw):
    return TestClient(build_app(Settings(internal_api_key="k", **kw)))


@pytest.fixture()
def sent(monkeypatch):
    out = []
    monkeypatch.setattr(mailer, "send_email", lambda s, to, subj, body, reply_to=None: out.append({"to": to, "subject": subj, "body": body, "reply_to": reply_to}))
    return out


def test_requires_key():
    assert client().post("/internal/lead", json=PAYLOAD).status_code == 401
    assert client().post("/internal/alert", json={"subject": "s", "text": "t"}).status_code == 401


def test_sends_both_emails_and_reports_unconfigured_channels_as_skipped(sent):
    r = client().post("/internal/lead", json=PAYLOAD, headers=KEY)
    assert r.json() == {"team_email": "sent", "ack_email": "sent", "slack": "skipped", "crm": "skipped"}
    assert {m["to"] for m in sent} == {"sales@weam.local", "dana@brand.com"}
    team = next(m for m in sent if m["to"] == "sales@weam.local")
    assert team["reply_to"] == "dana@brand.com", "the team can answer by pressing reply"
    assert "over 100" in team["subject"] and "Brand Co" in team["subject"]


def test_one_failure_does_not_block_other(monkeypatch):
    def flaky(s, to, subj, body, reply_to=None):
        if to.startswith("sales"):
            raise RuntimeError("smtp down")
    monkeypatch.setattr(mailer, "send_email", flaky)
    r = client().post("/internal/lead", json=PAYLOAD, headers=KEY).json()
    assert r["team_email"].startswith("failed") and r["ack_email"] == "sent"


@pytest.mark.parametrize("tier,locations,expected", [
    ("overlay", 300, "enterprise@weam.local"), ("full_system", 40, "smb@weam.local"),
])
def test_routes_by_size_tier(sent, tier, locations, expected):
    client(team_email_smb="smb@weam.local", team_email_enterprise="enterprise@weam.local").post(
        "/internal/lead", json={**PAYLOAD, "size_tier": tier, "locations": locations}, headers=KEY)
    assert [m["to"] for m in sent if m["to"].endswith("weam.local")] == [expected]


def test_tier_routing_falls_back_to_the_team_address(sent):
    client(team_email="all@weam.local").post("/internal/lead", json={**PAYLOAD, "size_tier": "full_system"}, headers=KEY)
    assert "all@weam.local" in [m["to"] for m in sent]


def test_visitor_text_cannot_add_email_headers(monkeypatch):
    captured = []

    class FakeSMTP:
        def __init__(self, *a, **k): ...
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def send_message(self, msg): captured.append(msg)
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)
    evil = "Acme\r\nBcc: victim@example.com\r\nX-Injected: yes"
    r = client().post("/internal/lead", json={**PAYLOAD, "company": evil}, headers=KEY).json()
    assert r["team_email"] == "sent"
    msg = next(m for m in captured if m["To"] == "sales@weam.local")
    assert msg["Bcc"] is None and msg["X-Injected"] is None
    assert "\n" not in msg["Subject"] and "\r" not in msg["Subject"]


def test_slack_text_is_escaped_so_a_visitor_cannot_ping_everyone(monkeypatch):
    posted = []
    monkeypatch.setattr(mailer, "post_slack", lambda url, text: posted.append(text))
    monkeypatch.setattr(mailer, "send_email", lambda *a, **k: None)
    client(slack_webhook_url="https://hooks.example/x").post("/internal/lead", json={**PAYLOAD, "company": "<!channel> & <http://evil|click>"}, headers=KEY)
    assert "<!channel>" not in posted[0] and "&lt;!channel&gt;" in posted[0] and "&amp;" in posted[0]


# ---- CRM -------------------------------------------------------------------------------------------------------------
def crm_client(monkeypatch, handler):
    monkeypatch.setattr(crm, "_transport", httpx.MockTransport(handler))
    monkeypatch.setattr(crm.push_hubspot.retry, "wait", wait_none())
    monkeypatch.setattr(mailer, "send_email", lambda *a, **k: None)
    return client(hubspot_token="tok", hubspot_base_url="https://crm.example")


def test_crm_receives_the_lead_with_utm_and_source_path(monkeypatch):
    seen = []

    def handler(req: httpx.Request):
        seen.append(req)
        return httpx.Response(200, json={"results": []})
    c = crm_client(monkeypatch, handler)
    r = c.post("/internal/lead", json={**PAYLOAD, "name": "Dana Cole", "utm": {"utm_source": "google", "utm_campaign": "q1"},
                                      "source_path": "/request-a-pilot/", "message": "Hello"}, headers=KEY).json()
    assert r["crm"] == "sent" and len(seen) == 1
    req = seen[0]
    assert req.url.path == "/crm/v3/objects/contacts/batch/upsert" and req.headers["authorization"] == "Bearer tok"
    item = json.loads(req.content)["inputs"][0]
    assert item["idProperty"] == "email" and item["id"] == "dana@brand.com"
    props = item["properties"]
    assert (props["firstname"], props["lastname"], props["company"]) == ("Dana", "Cole", "Brand Co")
    for needle in ("utm_source=google", "utm_campaign=q1", "/request-a-pilot/", "120 locations (overlay)", "Hello", "QuickBooks"):
        assert needle in props["message"]


def test_crm_server_error_is_retried_once_then_reported(monkeypatch):
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(503)
    r = crm_client(monkeypatch, handler).post("/internal/lead", json=PAYLOAD, headers=KEY).json()
    assert r["crm"].startswith("failed") and len(calls) == 2 and r["ack_email"] == "sent"


def test_crm_client_error_is_not_retried(monkeypatch):
    calls = []

    def handler(req):
        calls.append(1)
        return httpx.Response(401)
    assert crm_client(monkeypatch, handler).post("/internal/lead", json=PAYLOAD, headers=KEY).json()["crm"].startswith("failed")
    assert len(calls) == 1


def test_retry_with_channels_only_sends_the_missing_ones(monkeypatch, sent):
    c = crm_client(monkeypatch, lambda req: httpx.Response(200, json={}))
    r = c.post("/internal/lead", json={**PAYLOAD, "channels": ["crm"]}, headers=KEY).json()
    assert r == {"crm": "sent"} and sent == [], "no second acknowledgement email on a CRM-only retry"


# ---- templates and alerts --------------------------------------------------------------------------------------------
def test_ack_email_offers_the_booking_link_only_when_configured(sent):
    client().post("/internal/lead", json=PAYLOAD, headers=KEY)
    assert "pick a time" not in next(m for m in sent if m["to"] == "dana@brand.com")["body"]
    sent.clear()
    client(booking_url="https://cal.example/weam").post("/internal/lead", json=PAYLOAD, headers=KEY)
    assert "https://cal.example/weam" in next(m for m in sent if m["to"] == "dana@brand.com")["body"]


def test_internal_email_shows_source_page_and_campaign(sent):
    client().post("/internal/lead", json={**PAYLOAD, "utm": {"utm_source": "newsletter"}, "source_path": "/book-a-call/"}, headers=KEY)
    body = next(m for m in sent if m["to"] == "sales@weam.local")["body"]
    assert "Came from: /book-a-call/" in body and "utm_source=newsletter" in body


def test_alert_goes_to_the_team_and_slack(monkeypatch, sent):
    posted = []
    monkeypatch.setattr(mailer, "post_slack", lambda url, text: posted.append(text))
    r = client(slack_webhook_url="https://hooks.example/x").post("/internal/alert", json={"subject": "Spike", "text": "40 leads"}, headers=KEY).json()
    assert r == {"team_email": "sent", "slack": "sent"}
    assert sent[0]["subject"] == "Spike" and "Spike" in posted[0]
