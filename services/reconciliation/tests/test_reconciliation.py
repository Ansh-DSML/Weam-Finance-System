"""
FILE: services/reconciliation/tests/test_reconciliation.py
DOES: Tests the match engine against the reference example and CSV input.
HOLDS: $6,550 variance case, clean match, disagreeing sources, CSV happy path and bad CSV.
"""
from decimal import Decimal

from fastapi.testclient import TestClient
from reconciliation_service.config import Settings
from reconciliation_service.engine import match_unit
from reconciliation_service.main import build_app
from reconciliation_service.matching import canonical_unit
from reconciliation_service.schemas import Rules, UnitPeriod

RULES = Rules(royalty_pct=Decimal("6"))


def U(rep, sys_, dep):
    return UnitPeriod(unit="u", reported=Decimal(rep), system=Decimal(sys_), deposits=Decimal(dep))


def test_reference_variance():
    r = match_unit(U("118400", "124950", "124950"), RULES)
    assert r.status == "variance" and r.variance == Decimal("6550.00")
    assert r.variance_pct == Decimal("5.24") and r.royalty_shortfall == Decimal("393.00")
    assert "under_reported" in r.flags


def test_clean_match():
    assert match_unit(U("98000", "98000", "98000"), RULES).status == "matched"


def test_sources_disagree_needs_review():
    r = match_unit(U("76000", "81500", "76100"), RULES)
    assert r.status == "needs_review" and "system_vs_deposits_disagree" in r.flags


def test_over_reported():
    assert "over_reported" in match_unit(U("130000", "100000", "100000"), RULES).flags


def test_api_sample_and_csv():
    c = TestClient(build_app(Settings()))
    s = c.get("/api/v1/reconciliation/sample").json()
    j = c.post("/api/v1/reconciliation/match", json=s).json()
    assert j["summary"]["units"] == 3 and j["summary"]["needs_review"] == 1
    csv = "unit,period,reported,system,deposits\nA,2026-10,100,100,100\nB,2026-10,90,100,100\n"
    j = c.post("/api/v1/reconciliation/match-csv", json={"rules": {"royalty_pct": "6"}, "csv_text": csv}).json()
    assert j["summary"]["variance"] == 1
    assert c.post("/api/v1/reconciliation/match-csv", json={"rules": {"royalty_pct": "6"}, "csv_text": "a,b\n1,2"}).status_code == 422


def test_canonical_unit():
    assert canonical_unit("unit 042 austin", ["Unit 042 - Austin", "Unit 017 - Dallas"]) == "Unit 042 - Austin"
