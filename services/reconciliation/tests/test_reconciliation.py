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


# ---- Phase 7: the public sandbox must be safe to expose -------------------------------------------------

import pytest  # noqa: E402

PLAIN = Settings()
CLIENT = TestClient(build_app(PLAIN))
URL = "/api/v1/reconciliation"


def unit(**kw):
    return {"unit": "U", "period": "2026-10", "reported": "100", "system": "100", "deposits": "100", **kw}


def post_match(units, **rules):
    return CLIENT.post(f"{URL}/match", json={"rules": {"royalty_pct": "6", **rules}, "units": units})


def test_the_reference_example_through_the_api_is_exactly_the_published_one():
    j = post_match(CLIENT.get(f"{URL}/sample").json()["units"]).json()
    u42 = j["results"][0]
    assert (u42["variance"], u42["variance_pct"], u42["royalty_shortfall"], u42["status"]) == ("6550.00", "5.24", "393.00", "variance")
    assert j["summary"] == {"units": 3, "matched": 1, "variance": 1, "needs_review": 1, "total_royalty_shortfall": "399.00"}   # 393.00 for Unit 042 plus 6.00 for Unit 088 (cash is the evidence there)


@pytest.mark.parametrize("bad", ["1e30", "1000000000001", "-1", "NaN", "Infinity", "abc", ""])
def test_absurd_or_invalid_amounts_are_a_422_never_a_500(bad):
    assert post_match([unit(reported=bad)]).status_code == 422


def test_the_largest_allowed_amount_still_computes_to_the_cent():
    r = post_match([unit(reported="1000000000000", system="1000000000000", deposits="1000000000000")])
    assert r.status_code == 200 and r.json()["results"][0]["royalty_expected"] == "60000000000.00"


def test_tiny_and_zero_amounts_are_fine():
    j = post_match([unit(reported="0", system="0", deposits="0"), unit(reported="0.001", system="0.002", deposits="0.002")]).json()
    assert j["summary"]["units"] == 2


def test_rules_are_bounded():
    assert post_match([unit()], royalty_pct="101").status_code == 422
    assert post_match([unit()], tolerance_pct="21").status_code == 422
    assert post_match([unit()], royalty_pct="-1").status_code == 422


def test_too_many_units_is_413_with_a_plain_sentence():
    ok = post_match([unit()] * PLAIN.max_units)
    assert ok.status_code == 200
    big = post_match([unit()] * (PLAIN.max_units + 1))
    assert big.status_code == 413 and str(PLAIN.max_units) in big.json()["detail"]
    assert post_match([]).status_code == 422


def test_overlong_names_are_refused():
    assert post_match([unit(unit="x" * 81)]).status_code == 422
    assert post_match([unit(unit="x" * 80)]).status_code == 200


def csv_post(text, **rules):
    return CLIENT.post(f"{URL}/match-csv", json={"rules": {"royalty_pct": "6", **rules}, "csv_text": text})


def test_csv_amounts_stay_exact_and_accept_common_spreadsheet_formatting():
    text = 'Unit , Period, Reported ,SYSTEM,deposits\nA,2026-10,"$1,234.56",1234.56,1234.56\nB,2026-10,0.10,0.30,0.30\n'
    j = csv_post(text).json()
    assert j["results"][0]["status"] == "matched" and j["results"][0]["evidence"] == "1234.56"
    assert j["results"][1]["variance"] == "0.20"


def test_csv_limits_and_errors_are_plain_sentences():
    rows = "unit,reported,system,deposits\n" + "A,1,1,1\n" * (PLAIN.max_units + 1)
    assert csv_post(rows).status_code == 422 and "at most" in csv_post(rows).json()["detail"]
    assert csv_post("unit,reported,system,deposits\n").status_code == 422
    assert csv_post("unit,reported,system,deposits\nA,,1,1\n").status_code == 422
    assert csv_post("unit,reported,system,deposits\nA,abc,1,1\n").status_code == 422
    huge = "unit,reported,system,deposits\n" + "A,1,1,1\n" * 40_000
    assert csv_post(huge).status_code == 413
    assert csv_post("\x00\x01 not a csv").status_code == 422
    assert csv_post("a,b\n1,2").status_code == 422


def test_csv_with_a_large_file_costs_no_more_than_a_small_one():
    import time
    rows = "unit,reported,system,deposits\n" + "A,1,1,1\n" * 20_000          # 140 KB: under the byte limit, far over the row limit
    t = time.perf_counter()
    r = csv_post(rows)
    assert r.status_code == 422 and time.perf_counter() - t < 1.0


def test_matching_is_deterministic_and_order_independent_for_totals():
    units = [unit(unit=f"U{i}", reported=str(90 + i), system="100", deposits="100") for i in range(10)]
    a = post_match(units).json()["summary"]
    b = post_match(list(reversed(units))).json()["summary"]
    assert a == b
