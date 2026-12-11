"""
FILE: services/integrations/tests/test_integrations.py
DOES: Tests catalogue shape, filtering and the honest-status rule.
HOLDS: Counts, category filter, 404, planned connectors never advertise a sync mode.
"""
from fastapi.testclient import TestClient
from integrations_service.config import Settings
from integrations_service.main import build_app

c = TestClient(build_app(Settings()))


def test_catalogue_and_filter():
    j = c.get("/api/v1/integrations/catalogue").json()
    assert len(j["items"]) >= 30 and len(j["categories"]) == 8
    f = c.get("/api/v1/integrations/catalogue", params={"category": "field_service"}).json()
    assert f["items"] and all(i["category"] == "field_service" for i in f["items"])


def test_planned_connectors_do_not_claim_sync_mode():
    j = c.get("/api/v1/integrations/catalogue").json()
    assert all(i["sync_label"] == "On request" for i in j["items"] if i["status"] != "live")


def test_one_and_404():
    assert c.get("/api/v1/integrations/servicetitan").json()["name"] == "ServiceTitan"
    assert c.get("/api/v1/integrations/nope").status_code == 404
