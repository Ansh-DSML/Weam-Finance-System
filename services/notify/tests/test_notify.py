"""
FILE: services/notify/tests/test_notify.py
DOES: Tests auth, templates and channel isolation using fakes instead of real SMTP.
HOLDS: Missing key rejected, both emails sent, one failing channel does not stop the other.
"""
from fastapi.testclient import TestClient
from notify_service import mailer
from notify_service.config import Settings
from notify_service.main import build_app

PAYLOAD = {"id": "1", "kind": "pilot", "name": "Dana", "email": "dana@brand.com", "company": "Brand Co",
           "locations": 120, "size_tier": "overlay", "stack": ["QuickBooks"]}


def client():
    return TestClient(build_app(Settings(internal_api_key="k")))


def test_requires_key():
    assert client().post("/internal/lead", json=PAYLOAD).status_code == 401


def test_sends_both_emails(monkeypatch):
    sent = []
    monkeypatch.setattr(mailer, "send_email", lambda s, to, subj, body: sent.append((to, subj)))
    r = client().post("/internal/lead", json=PAYLOAD, headers={"X-Internal-Key": "k"})
    assert r.json() == {"team_email": "sent", "ack_email": "sent"}
    assert [t for t, _ in sent] == ["sales@weam.local", "dana@brand.com"]


def test_one_failure_does_not_block_other(monkeypatch):
    def flaky(s, to, subj, body):
        if to.startswith("sales"):
            raise RuntimeError("smtp down")
    monkeypatch.setattr(mailer, "send_email", flaky)
    r = client().post("/internal/lead", json=PAYLOAD, headers={"X-Internal-Key": "k"}).json()
    assert r["team_email"].startswith("failed") and r["ack_email"] == "sent"
