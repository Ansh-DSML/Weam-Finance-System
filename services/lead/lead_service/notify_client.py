"""
FILE: services/lead/lead_service/notify_client.py
DOES: Tiny HTTP client that tells the notify service about a new lead.
HOLDS: send_lead(): POST with the internal key, 3 second timeout, never raises.
"""
import logging

import httpx

log = logging.getLogger("lead.notify")


def send_lead(notify_url: str, internal_key: str, payload: dict) -> bool:
    if not notify_url:
        return False
    try:
        r = httpx.post(f"{notify_url.rstrip('/')}/internal/lead", json=payload,
                       headers={"X-Internal-Key": internal_key}, timeout=3.0)
        r.raise_for_status()
        return True
    except Exception as exc:  # notification problems must never fail the form
        log.warning("notify failed: %s", exc)
        return False
