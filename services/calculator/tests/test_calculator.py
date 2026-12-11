"""
FILE: services/calculator/tests/test_calculator.py
DOES: Tests the maths and bounds of the calculator.
HOLDS: The $129,600 reference case, path switching, CTA hint, validation errors.
"""
from calculator_service.config import Settings
from calculator_service.main import build_app
from fastapi.testclient import TestClient

c = TestClient(build_app(Settings()))
BASE = {"locations": 120, "avg_unit_revenue": 900000, "royalty_rate_pct": 6, "close_days": 20}


def test_reference_case():
    j = c.post("/api/v1/calculator/estimate", json=BASE).json()
    assert j["annual_leakage_usd"] == 129600
    assert j["hours_reclaimed_per_quarter"] == 50
    assert j["recommended_path"] == "overlay" and j["recommended_cta"] == "pilot"


def test_small_brand_is_full_system_and_book():
    j = c.post("/api/v1/calculator/estimate", json={**BASE, "locations": 20}).json()
    assert j["recommended_path"] == "full_system" and j["recommended_cta"] == "book"


def test_bounds():
    assert c.post("/api/v1/calculator/estimate", json={**BASE, "locations": 0}).status_code == 422
    assert c.post("/api/v1/calculator/estimate", json={**BASE, "royalty_rate_pct": 40}).status_code == 422
