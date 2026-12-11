"""
FILE: services/integrations/integrations_service/repository.py
DOES: Loads the JSON catalogue and turns raw entries into display objects.
HOLDS: load() and the status-to-label rule (only live connectors advertise a sync mode).
"""
import json
from pathlib import Path

LABELS = {"webhook": "Real-time", "bank_feed_daily": "Daily", "scheduled": "Scheduled", "manual_import": "On request"}


def sync_label(item: dict) -> str:
    if item.get("status") == "live" and item.get("verified"):
        return LABELS.get(item.get("sync_mode") or "", "On request")
    return "On request"


def load(path: str) -> dict:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    items = [{**i, "sync_label": sync_label(i)} for i in raw["items"]]
    return {"categories": raw["categories"], "items": items}
