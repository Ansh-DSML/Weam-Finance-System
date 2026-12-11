"""
FILE: tests/e2e/test_gateway_smoke.py
DOES: Smoke test of the real stack through the gateway.
HOLDS: Calculator round trip, catalogue availability, lead submission.
"""
import os

import httpx
import pytest

BASE = os.getenv("GATEWAY_URL")
pytestmark = pytest.mark.skipif(not BASE, reason="GATEWAY_URL not set (stack not running)")


def test_calculator_via_gateway():
    r = httpx.post(f"{BASE}/api/v1/calculator/estimate",
                   json={"locations": 120, "avg_unit_revenue": 900000, "royalty_rate_pct": 6, "close_days": 20})
    assert r.status_code == 200 and r.json()["annual_leakage_usd"] == 129600


def test_catalogue_via_gateway():
    assert len(httpx.get(f"{BASE}/api/v1/integrations/catalogue").json()["items"]) > 10


def test_lead_via_gateway():
    r = httpx.post(f"{BASE}/api/v1/leads/book-call",
                   json={"name": "Smoke Test", "email": "smoke@example.com", "company": "Smoke Co", "locations": 5, "consent": True})
    assert r.status_code == 201
