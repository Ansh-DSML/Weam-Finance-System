"""
FILE: services/integrations/tests/test_integrations.py
DOES: Tests the catalogue: shape, filters, counts, and above all the honesty rules (Task 6.1).
HOLDS: The shipped file is valid and has nothing live yet; planned/unverified connectors never show a sync mode (in the label OR the sync_mode field); live needs verified AND a
      date; beta is labelled as beta; counts and ordering; one test per kind of bad edit (each must be refused with a clear sentence); a broken edit keeps the last good copy;
      the file is parsed once, not per request.
"""
import copy
import json
import os
import time
from datetime import date

import pytest
from fastapi.testclient import TestClient
from integrations_service import repository
from integrations_service.config import DEFAULT_FILE, Settings
from integrations_service.main import build_app
from integrations_service.repository import public_status, sync_label, validate

RAW = json.loads(open(DEFAULT_FILE, encoding="utf-8").read())
c = TestClient(build_app(Settings()))


def client_for(raw: dict, tmp_path):
    f = tmp_path / "integrations.json"
    f.write_text(json.dumps(raw), encoding="utf-8")
    return TestClient(build_app(Settings(data_file=str(f)))), f


def with_changes(**by_slug):
    raw = copy.deepcopy(RAW)
    for it in raw["items"]:
        if it["slug"] in by_slug:
            it.update(by_slug[it["slug"]])
    return raw


# ---------------------------------------------------------------- the file we ship

def test_the_shipped_catalogue_is_valid_and_says_what_is_true_today():
    assert validate(RAW) == []
    j = c.get("/api/v1/integrations/catalogue").json()
    assert j["counts"] == {"live": 0, "beta": 0, "on_request": len(RAW["items"]), "total": len(RAW["items"])}, "nothing has been proven live yet"
    assert len(j["items"]) >= 30 and len(j["categories"]) == 8
    assert sum(cat["count"] for cat in j["categories"]) == len(j["items"])


def test_nothing_unproven_advertises_how_it_syncs():
    j = c.get("/api/v1/integrations/catalogue").json()
    for i in j["items"]:
        assert i["status"] == "on_request" and i["sync_label"] == "On request" and i["sync_mode"] is None and i["verified_on"] is None, i["slug"]
    assert "scheduled" not in json.dumps(j) and "webhook" not in json.dumps(j), "the intended mode must not leak through any field"


def test_category_filter_and_one_and_404():
    f = c.get("/api/v1/integrations/catalogue", params={"category": "field_service"}).json()
    assert f["items"] and all(i["category"] == "field_service" for i in f["items"])
    assert f["counts"]["total"] == len(RAW["items"]), "counts describe the whole catalogue, not the filtered view"
    assert c.get("/api/v1/integrations/servicetitan").json()["name"] == "ServiceTitan"
    assert c.get("/api/v1/integrations/nope").status_code == 404
    assert c.get("/api/v1/integrations/catalogue", params={"status": "live"}).json()["items"] == []
    assert c.get("/api/v1/integrations/catalogue", params={"status": "bogus"}).status_code == 422


# ---------------------------------------------------------------- the honesty rule, by status

@pytest.mark.parametrize("status,verified,shown,label", [
    ("planned", False, "on_request", "On request"),
    ("beta", False, "beta", "Beta"),
    ("live", False, "on_request", "On request"),         # live but no proof yet: not advertised
    ("live", True, "live", "Real-time"),
])
def test_what_each_status_shows(status, verified, shown, label):
    item = {"status": status, "verified": verified, "sync_mode": "webhook"}
    assert public_status(item) == shown and sync_label(item) == label


def test_a_verified_live_connector_shows_its_mode_date_and_goes_first(tmp_path):
    raw = with_changes(**{"netsuite": {"status": "live", "verified": True, "verified_on": "2026-11-20", "evidence": "WEAM-101 sync log", "sync_mode": "scheduled"},
                          "xero": {"status": "beta"},
                          "quickbooks-online": {"status": "live", "verified": False}})
    client, _ = client_for(raw, tmp_path)
    j = client.get("/api/v1/integrations/catalogue").json()
    assert j["counts"]["live"] == 1 and j["counts"]["beta"] == 1 and j["counts"]["on_request"] == len(RAW["items"]) - 2
    assert [i["slug"] for i in j["items"][:2]] == ["netsuite", "xero"], "live first, then beta, then everything else"
    ns = client.get("/api/v1/integrations/netsuite").json()
    assert "evidence" not in json.dumps(client.get("/api/v1/integrations/catalogue").json()), "internal proof references are never published"
    assert ns["status"] == "live" and ns["sync_mode"] == "scheduled" and ns["sync_label"] == "Scheduled" and ns["verified_on"] == "2026-11-20"
    assert client.get("/api/v1/integrations/xero").json()["sync_mode"] is None, "beta does not show a sync mode"
    qb = client.get("/api/v1/integrations/quickbooks-online").json()
    assert qb["status"] == "on_request" and qb["sync_mode"] is None, "status live without verified is not public"
    only_live = client.get("/api/v1/integrations/catalogue", params={"status": "live"}).json()
    assert [i["slug"] for i in only_live["items"]] == ["netsuite"]


# ---------------------------------------------------------------- bad edits are refused, one sentence each

@pytest.mark.parametrize("change,fragment", [
    ({"quickbooks-online": {"verified": True}}, "only a connector with status 'live' can be verified"),
    ({"quickbooks-online": {"status": "live", "verified": True}}, "needs verified_on"),
    ({"quickbooks-online": {"status": "live", "verified": True, "verified_on": "2099-01-01", "evidence": "x"}}, "in the future"),
    ({"quickbooks-online": {"status": "live", "verified": True, "verified_on": "last tuesday", "evidence": "x"}}, "needs verified_on"),
    ({"quickbooks-online": {"status": "live", "verified": True, "verified_on": "2026-01-01"}}, "needs 'evidence'"),
    ({"quickbooks-online": {"verified_on": "2026-01-01"}}, "only for verified connectors"),
    ({"quickbooks-online": {"status": "launched"}}, "status must be one of"),
    ({"quickbooks-online": {"sync_mode": "telepathy"}}, "sync_mode must be one of"),
    ({"quickbooks-online": {"category": "crypto"}}, "unknown category"),
    ({"quickbooks-online": {"slug": "QuickBooks Online"}}, "slug must be lower-case"),
    ({"quickbooks-online": {"verified": "yes"}}, "verified must be true or false"),
    ({"quickbooks-online": {"name": ""}}, "missing 'name'"),
])
def test_each_kind_of_bad_edit_is_refused_with_a_clear_sentence(change, fragment, tmp_path):
    raw = with_changes(**change)
    assert any(fragment in p for p in validate(raw)), validate(raw)
    f = tmp_path / "bad.json"
    f.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="quickbooks|slug|item"):
        build_app(Settings(data_file=str(f)))           # the service will not even start


def test_duplicate_slugs_and_duplicate_categories_are_refused():
    raw = copy.deepcopy(RAW)
    raw["items"].append(copy.deepcopy(raw["items"][0]))
    assert any("duplicate slug" in p for p in validate(raw))
    raw = copy.deepcopy(RAW)
    raw["categories"].append(copy.deepcopy(raw["categories"][0]))
    assert any("category keys must be unique" in p for p in validate(raw))
    assert validate({"items": []}) == ["the file needs a 'categories' list and an 'items' list"]


def test_every_shipped_connector_is_planned_until_someone_proves_otherwise():
    """If this fails because someone set a connector live: good, update the test with the evidence reference. It exists so that nobody does it by accident."""
    assert {i["status"] for i in RAW["items"]} == {"planned"} and not any(i.get("verified") for i in RAW["items"])


# ---------------------------------------------------------------- operation

def test_the_file_is_parsed_once_and_again_only_when_it_changes(tmp_path, monkeypatch):
    client, f = client_for(RAW, tmp_path)
    calls = {"n": 0}
    real = repository._shape

    def counting(raw):
        calls["n"] += 1
        return real(raw)
    monkeypatch.setattr(repository, "_shape", counting)
    for _ in range(50):
        assert client.get("/api/v1/integrations/catalogue").status_code == 200
    assert calls["n"] == 0, "50 requests must not re-read the file"
    changed = with_changes(**{"xero": {"status": "beta"}})
    f.write_text(json.dumps(changed), encoding="utf-8")
    os.utime(f, ns=(time.time_ns() + 5_000_000_000, time.time_ns() + 5_000_000_000))
    assert client.get("/api/v1/integrations/catalogue").json()["counts"]["beta"] == 1 and calls["n"] == 1


def test_a_broken_edit_while_running_keeps_serving_the_last_good_catalogue(tmp_path):
    client, f = client_for(RAW, tmp_path)
    good = client.get("/api/v1/integrations/catalogue").json()
    bad = with_changes(**{"xero": {"status": "live", "verified": True}})          # no verified_on
    f.write_text(json.dumps(bad), encoding="utf-8")
    os.utime(f, ns=(time.time_ns() + 9_000_000_000, time.time_ns() + 9_000_000_000))
    again = client.get("/api/v1/integrations/catalogue")
    assert again.status_code == 200 and again.json() == good, "visitors keep seeing the last valid list while the file is wrong"


def test_response_is_small_enough_to_cache_and_ship():
    assert len(c.get("/api/v1/integrations/catalogue").content) < 20_000


def test_validate_uses_today_for_the_future_check():
    raw = with_changes(**{"xero": {"status": "live", "verified": True, "verified_on": date.today().isoformat(), "evidence": "WEAM-102"}})
    assert validate(raw) == []
