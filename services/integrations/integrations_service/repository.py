"""
FILE: services/integrations/integrations_service/repository.py
DOES: Loads the JSON catalogue, checks it, and turns raw entries into what the public may see.
HOLDS: validate() (every rule a catalogue edit must obey, including that 'verified' carries a date and evidence that is never published), load() (cached until the file changes, keeps serving the last good copy if an edit is broken), public_status()
      and sync_label() (the honesty rule: only a connector that is `live` AND `verified` shows how it syncs or counts as live), counts, and the live/beta/on-request ordering.
"""
import json
import logging
import re
import threading
from datetime import date
from pathlib import Path

log = logging.getLogger("integrations")

LABELS = {"webhook": "Real-time", "bank_feed_daily": "Daily", "scheduled": "Scheduled", "manual_import": "On request"}
STATUSES = ("planned", "beta", "live")
PUBLIC_STATUSES = ("live", "beta", "on_request")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def public_status(item: dict) -> str:
    """What visitors are told. `live` needs proof (verified), otherwise the connector is only available on request."""
    if item.get("status") == "live" and item.get("verified"):
        return "live"
    if item.get("status") == "beta":
        return "beta"
    return "on_request"


def sync_label(item: dict) -> str:
    kind = public_status(item)
    if kind == "live":
        return LABELS.get(item.get("sync_mode") or "", "On request")
    return "Beta" if kind == "beta" else "On request"


def validate(raw: dict, today: date | None = None) -> list[str]:
    """Every problem in a catalogue, as plain sentences. An empty list means the file may be served."""
    today = today or date.today()
    problems: list[str] = []
    cats = raw.get("categories")
    items = raw.get("items")
    if not isinstance(cats, list) or not isinstance(items, list):
        return ["the file needs a 'categories' list and an 'items' list"]
    cat_keys = [c.get("key") for c in cats]
    if len(set(cat_keys)) != len(cat_keys):
        problems.append("category keys must be unique")
    seen: set[str] = set()
    for n, i in enumerate(items, 1):
        slug = i.get("slug", "")
        where = f"item {n} ({slug or 'no slug'})"
        if not isinstance(slug, str) or not SLUG.match(slug):
            problems.append(f"{where}: slug must be lower-case words joined by hyphens")
        if slug in seen:
            problems.append(f"{where}: duplicate slug")
        seen.add(slug)
        for key in ("name", "logo", "category", "sync_mode", "status"):
            if not i.get(key):
                problems.append(f"{where}: missing '{key}'")
        if i.get("category") not in cat_keys:
            problems.append(f"{where}: unknown category '{i.get('category')}'")
        if i.get("sync_mode") not in LABELS:
            problems.append(f"{where}: sync_mode must be one of {', '.join(LABELS)}")
        if i.get("status") not in STATUSES:
            problems.append(f"{where}: status must be one of {', '.join(STATUSES)}")
        verified = i.get("verified", False)
        if not isinstance(verified, bool):
            problems.append(f"{where}: verified must be true or false")
        if verified and i.get("status") != "live":
            problems.append(f"{where}: only a connector with status 'live' can be verified")
        on = i.get("verified_on")
        if verified:
            try:
                if date.fromisoformat(str(on)) > today:
                    problems.append(f"{where}: verified_on is in the future")
            except ValueError:
                problems.append(f"{where}: a verified connector needs verified_on as a date (YYYY-MM-DD): the day a production sync was seen")
            if not str(i.get("evidence") or "").strip():
                problems.append(f"{where}: a verified connector needs 'evidence' (where the production sync can be seen: a ticket, a log link, a note)")
        elif on:
            problems.append(f"{where}: verified_on is only for verified connectors")
    return problems


def _shape(raw: dict) -> dict:
    items = []
    for i in raw["items"]:
        kind = public_status(i)
        items.append({
            "slug": i["slug"], "logo": i["logo"], "name": i["name"], "category": i["category"],
            "status": kind,
            "sync_mode": i["sync_mode"] if kind == "live" else None,        # the intended mode of an unfinished connector is never published
            "sync_label": sync_label(i),
            "verified_on": i.get("verified_on") if kind == "live" else None,
        })
    order = {k: n for n, k in enumerate(PUBLIC_STATUSES)}
    items.sort(key=lambda x: order[x["status"]])                            # stable: live first, then beta, then on request, file order inside each
    counts = {k: sum(1 for x in items if x["status"] == k) for k in PUBLIC_STATUSES}
    counts["total"] = len(items)
    per_cat = {c["key"]: sum(1 for x in items if x["category"] == c["key"]) for c in raw["categories"]}
    categories = [{**c, "count": per_cat[c["key"]]} for c in raw["categories"]]
    return {"categories": categories, "items": items, "counts": counts}


_cache: dict[str, tuple[int, dict]] = {}
_lock = threading.Lock()


def load(path: str) -> dict:
    """The public catalogue. Parsed once and again only when the file changes; if an edit breaks the rules the last good copy keeps being served and the problem is logged."""
    p = Path(path)
    mtime = p.stat().st_mtime_ns
    with _lock:
        hit = _cache.get(path)
        if hit and hit[0] == mtime:
            return hit[1]
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            problems = validate(raw)
            if problems:
                raise ValueError("; ".join(problems))
        except (ValueError, OSError) as exc:
            if hit:
                log.error("catalogue file is invalid, serving the previous version: %s", exc)
                _cache[path] = (mtime, hit[1])
                return hit[1]
            raise
        data = _shape(raw)
        _cache[path] = (mtime, data)
        return data
