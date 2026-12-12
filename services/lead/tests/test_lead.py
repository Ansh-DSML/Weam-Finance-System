"""
FILE: services/lead/tests/test_lead.py
DOES: Tests the lead service end to end with an in-memory database.
HOLDS: Valid submissions, size tiers, honeypot, consent rule, events, admin auth.
"""
import pytest
from fastapi.testclient import TestClient
from lead_service.config import Settings
from lead_service.main import build_app

GOOD = {"name": "Dana Cole", "email": "dana@brand.com", "company": "Brand Co", "locations": 120, "consent": True}


@pytest.fixture()
def client():
    return TestClient(build_app(Settings(database_url="sqlite://", notify_url="", internal_api_key="k")))


def test_book_call_over_100_is_overlay(client):
    r = client.post("/api/v1/leads/book-call", json=GOOD)
    assert r.status_code == 201 and r.json()["size_tier"] == "overlay"


def test_pilot_100_or_fewer_is_full_system(client):
    r = client.post("/api/v1/leads/pilot", json={**GOOD, "locations": 100})
    assert r.json()["size_tier"] == "full_system"


def test_consent_required(client):
    assert client.post("/api/v1/leads/pilot", json={**GOOD, "consent": False}).status_code == 422


def test_honeypot_not_stored(client):
    r = client.post("/api/v1/leads/pilot", json={**GOOD, "website": "http://spam"})
    assert r.json()["id"] == "ignored"
    assert client.get("/api/v1/leads/admin/list", headers={"X-Internal-Key": "k"}).json() == []


def test_admin_requires_key_and_lists(client):
    client.post("/api/v1/leads/book-call", json=GOOD)
    assert client.get("/api/v1/leads/admin/list").status_code == 401
    rows = client.get("/api/v1/leads/admin/list", headers={"X-Internal-Key": "k"}).json()
    assert len(rows) == 1 and rows[0]["company"] == "Brand Co"


def test_event_accepted_and_validated(client):
    assert client.post("/api/v1/leads/events", json={"name": "cta_click", "path": "/", "props": {"cta": "book"}}).status_code == 204
    assert client.post("/api/v1/leads/events", json={"name": "BAD NAME", "path": "/"}).status_code == 422
    assert client.post("/api/v1/leads/events", json={"name": "not_in_the_allow_list", "path": "/"}).status_code == 422
