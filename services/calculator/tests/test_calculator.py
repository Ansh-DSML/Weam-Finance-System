"""
FILE: services/calculator/tests/test_calculator.py
DOES: Tests the maths, range, explanation, bounds and caching of the calculator.
HOLDS: The $64,800 reference case, low/expected/high ordering and exact values, monotonic behaviour over random inputs, path switching at 100/101 locations,
      the formula steps agreeing with the numbers, rounding, GET equal to POST with Cache-Control, validation errors, and settings that must be consistent.
"""
import random
from decimal import Decimal

import pytest
from calculator_service.config import Settings
from calculator_service.logic import estimate
from calculator_service.main import build_app
from calculator_service.schemas import EstimateIn
from fastapi.testclient import TestClient
from pydantic import ValidationError

c = TestClient(build_app(Settings()))
BASE = {"locations": 120, "avg_unit_revenue": 900000, "royalty_rate_pct": 6, "close_days": 20}
URL = "/api/v1/calculator/estimate"


def run(**kw):
    return estimate(EstimateIn(**{**BASE, **kw}), Settings())


def test_reference_case():
    j = c.post(URL, json=BASE).json()
    assert j["annual_leakage_usd"] == 64800
    assert j["hours_reclaimed_per_quarter"] == 50
    assert j["recommended_path"] == "overlay" and j["recommended_cta"] == "pilot"


def test_the_range_is_low_expected_high_with_the_documented_assumptions():
    j = c.post(URL, json=BASE).json()
    assert (j["annual_leakage_low_usd"], j["annual_leakage_usd"], j["annual_leakage_high_usd"]) == (32400, 64800, 97200)   # 0.5 % / 1 % / 1.5 %
    assert (j["hours_reclaimed_low"], j["hours_reclaimed_per_quarter"], j["hours_reclaimed_high"]) == (36, 50, 61)           # 50 % / 70 % / 85 %
    assert j["assumptions"]["understatement_low_pct"] == 0.5 and j["assumptions"]["automation_share_high"] == 0.85


def test_small_brand_is_full_system_and_book():
    j = c.post(URL, json={**BASE, "locations": 20}).json()
    assert j["recommended_path"] == "full_system" and j["recommended_cta"] == "book"


@pytest.mark.parametrize("locations,path", [(1, "full_system"), (100, "full_system"), (101, "overlay"), (2000, "overlay")])
def test_the_path_switches_exactly_after_100_locations(locations, path):
    assert run(locations=locations)["recommended_path"] == path


def test_cta_switches_at_the_pilot_threshold():
    at_it = run(locations=100, avg_unit_revenue=1_000_000, royalty_rate_pct=5)            # 100 x 1,000,000 x 5 % x 1 % = 50,000 exactly: not below
    assert at_it["annual_leakage_usd"] == 50000 and at_it["recommended_cta"] == "pilot"
    assert run(locations=99, avg_unit_revenue=1_000_000, royalty_rate_pct=5)["recommended_cta"] == "book"


def test_properties_hold_over_many_random_inputs():
    rnd = random.Random(7)
    for _ in range(400):
        args = {"locations": rnd.randint(1, 2000), "avg_unit_revenue": rnd.randrange(100_000, 10_000_001, 50_000),
                "royalty_rate_pct": rnd.choice([0.5, 3, 4.5, 6, 7.5, 12, 15]), "close_days": rnd.randint(1, 60)}
        r = run(**args)
        assert r["annual_leakage_low_usd"] <= r["annual_leakage_usd"] <= r["annual_leakage_high_usd"]
        assert r["hours_reclaimed_low"] <= r["hours_reclaimed_per_quarter"] <= r["hours_reclaimed_high"]
        assert r["annual_leakage_usd"] >= 0 and r["hours_reclaimed_per_quarter"] >= 0
        more = run(**{**args, "locations": min(2000, args["locations"] + 1)})
        assert more["annual_leakage_usd"] >= r["annual_leakage_usd"] and more["hours_reclaimed_per_quarter"] >= r["hours_reclaimed_per_quarter"]
        longer = run(**{**args, "close_days": min(60, args["close_days"] + 1)})
        assert longer["hours_reclaimed_per_quarter"] >= r["hours_reclaimed_per_quarter"] and longer["annual_leakage_usd"] == r["annual_leakage_usd"]


def test_extremes_stay_inside_integer_and_display_limits():
    top = run(locations=2000, avg_unit_revenue=10_000_000, royalty_rate_pct=15)
    assert top["annual_leakage_high_usd"] == 2000 * 10_000_000 * 15 // 100 * 3 // 200 == 45_000_000
    bottom = run(locations=1, avg_unit_revenue=100_000, royalty_rate_pct=0.5)
    assert bottom["annual_leakage_low_usd"] == 3 and bottom["hours_reclaimed_low"] >= 0


def test_money_is_rounded_half_up_not_by_floats():
    assert run(locations=1, avg_unit_revenue=250_000, royalty_rate_pct=1.5)["annual_leakage_usd"] == 38       # 250,000 x 1.5 % x 1 % = 37.5 -> 38, half rounds up
    assert run(locations=1, avg_unit_revenue=100_050, royalty_rate_pct=0.5)["annual_leakage_usd"] == 5       # 5.0025 -> 5
    assert Decimal("0.1") + Decimal("0.2") == Decimal("0.3")                                                   # Decimal is what the service computes with


def test_the_explanation_uses_the_same_numbers_as_the_result():
    j = c.post(URL, json={**BASE, "locations": 80, "close_days": 30}).json()
    steps = {s["label"]: s["value"] for s in j["formula"]}
    assert f"${j['annual_leakage_usd']:,}" in steps["Annual leakage"] and f"${j['annual_leakage_high_usd']:,}" in steps["Annual leakage"]
    assert str(j["hours_reclaimed_per_quarter"]) in steps["Hours reclaimed per quarter"]
    assert "80 locations x $900,000 sales x 6% = $4,320,000" in steps["Royalties your brand should collect each year"]
    assert "30-day close" in steps["Manual reconciliation time"]
    assert len(j["formula"]) == 6


def test_a_different_assumption_changes_both_the_result_and_the_explanation():
    s = Settings(understatement_pct=2.5, understatement_high_pct=4)
    j = estimate(EstimateIn(**BASE), s)
    assert j["annual_leakage_usd"] == 162000 and "2.5%" in j["formula"][1]["value"] and "2.5%" in j["disclaimer"]


def test_get_gives_the_same_answer_as_post_and_can_be_cached():
    r = c.get(URL, params=BASE)
    assert r.status_code == 200 and r.json() == c.post(URL, json=BASE).json()
    assert "public" in r.headers["cache-control"] and "max-age=600" in r.headers["cache-control"]
    assert "cache-control" not in c.post(URL, json=BASE).headers, "POST answers are never marked cacheable"


def test_get_without_close_days_uses_the_default():
    q = {k: v for k, v in BASE.items() if k != "close_days"}
    assert c.get(URL, params=q).json()["annual_leakage_usd"] == 64800


def test_bounds():
    assert c.post(URL, json={**BASE, "locations": 0}).status_code == 422
    assert c.post(URL, json={**BASE, "royalty_rate_pct": 40}).status_code == 422


@pytest.mark.parametrize("params,field", [({**BASE, "locations": 0}, "locations"), ({**BASE, "avg_unit_revenue": 5}, "avg_unit_revenue"),
                                          ({**BASE, "royalty_rate_pct": "x"}, "royalty_rate_pct"), ({"locations": 5}, "avg_unit_revenue")])
def test_get_validation_names_the_field(params, field):
    r = c.get(URL, params=params)
    assert r.status_code == 422 and field in r.json()["errors"]
    assert "cache-control" not in r.headers, "errors must not be cached"


@pytest.mark.parametrize("bad", [{"understatement_low_pct": 3, "understatement_pct": 2}, {"understatement_pct": 5},
                                 {"automation_share_low": 0.9}, {"automation_share_high": 1.2}, {"automation_share_low": 0}])
def test_inconsistent_assumptions_refuse_to_load(bad):
    with pytest.raises(ValidationError):
        Settings(**bad)
