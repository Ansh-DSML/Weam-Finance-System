"""
FILE: services/lead/lead_service/notify_client.py
DOES: Tiny HTTP client that tells the notify service about a new lead (or sends it a team alert), and stops calling it while it is down.
HOLDS: send_lead() and send_alert(): POST with the internal key, never raise, return the per-channel result (None when notify could not be reached),
      and Breaker, a circuit breaker (5 failures in a row = skip calls for 30 seconds) so a dead notify service cannot pile up waiting threads.
"""
import logging
import threading
import time
from collections.abc import Callable

import httpx

log = logging.getLogger("lead.notify")


class Breaker:
    """Closed = calls go through. After `threshold` failures in a row it opens: calls are refused until `cooldown` seconds pass, then one trial call is allowed."""

    def __init__(self, threshold: int = 5, cooldown: float = 30.0, clock: Callable[[], float] = time.monotonic):
        self.threshold, self.cooldown, self.clock = threshold, cooldown, clock
        self._failures = 0
        self._opened_at: float | None = None
        self._lock = threading.Lock()

    def allow(self) -> bool:
        with self._lock:
            if self._opened_at is None:
                return True
            if self.clock() - self._opened_at >= self.cooldown:
                self._opened_at = self.clock()          # half-open: let one call try, the next waits another cooldown unless it succeeds
                return True
            return False

    def blocked(self) -> bool:
        """True while calls would be refused. Looking does not change anything (unlike allow(), which lets the one trial call through)."""
        with self._lock:
            return self._opened_at is not None and self.clock() - self._opened_at < self.cooldown

    def record(self, ok: bool) -> None:
        with self._lock:
            if ok:
                self._failures, self._opened_at = 0, None
                return
            self._failures += 1
            if self._failures >= self.threshold:
                self._opened_at = self.clock()

    @property
    def is_open(self) -> bool:
        return self._opened_at is not None


breaker = Breaker()


def _post(path: str, notify_url: str, internal_key: str, payload: dict, timeout: float, use: Breaker) -> dict | None:
    if not notify_url:
        return None
    if not use.allow():
        log.warning("notify circuit open, skipping %s", path)
        return None
    try:
        r = httpx.post(f"{notify_url.rstrip('/')}{path}", json=payload, headers={"X-Internal-Key": internal_key}, timeout=timeout)
        r.raise_for_status()
        use.record(True)
        return r.json()
    except Exception as exc:  # notification problems must never fail the form
        use.record(False)
        log.warning("notify failed: %s", exc)
        return None


def send_lead(notify_url: str, internal_key: str, payload: dict, timeout: float = 15.0, use: Breaker = breaker) -> dict | None:
    """Returns {channel: 'sent' | 'skipped' | 'failed: Reason'} or None when notify was unreachable."""
    return _post("/internal/lead", notify_url, internal_key, payload, timeout, use)


def send_alert(notify_url: str, internal_key: str, subject: str, text: str, timeout: float = 15.0, use: Breaker = breaker) -> dict | None:
    return _post("/internal/alert", notify_url, internal_key, {"subject": subject, "text": text}, timeout, use)
