"""
FILE: services/lead/lead_service/outbox.py
DOES: Makes sure every stored lead is also announced to the team: sends the notification, records what happened per channel, and retries what failed.
HOLDS: deliver() (one lead, optionally only the channels still missing), Dispatcher (a small bounded worker pool, so a slow notify service can never use up
      the threads that answer visitors), sweep() (the retry pass, safe with several service copies at once), status_of() (sent / partial / failed / disabled),
      SpikeGuard (alerts when leads per hour jump), and run_sweeper() for the app lifespan.
"""
import asyncio
import logging
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, or_, select, update

from . import notify_client
from .models import Lead

log = logging.getLogger("lead.outbox")
GRACE = timedelta(minutes=2)             # a lead younger than this is probably still being delivered for the first time
GIVE_UP_AFTER = timedelta(hours=24)      # older leads are left for a human; the data is safe in the database


def status_of(result: dict[str, str]) -> str:
    states = [v for v in result.values() if v != "skipped"]
    if not states:
        return "disabled"
    sent = [v for v in states if v == "sent"]
    return "sent" if len(sent) == len(states) else ("partial" if sent else "failed")


def lead_payload(lead: Lead, channels: list[str] | None = None) -> dict:
    return {"id": lead.id, "kind": lead.kind, "name": lead.name, "email": lead.email, "company": lead.company, "locations": lead.locations,
            "size_tier": lead.size_tier, "message": lead.message, "stack": lead.stack, "utm": lead.utm or {}, "source_path": lead.source_path,
            "channels": channels}


def _claim(factory, lead_id: str, attempts: int) -> bool:
    """Take the next delivery attempt. Only one caller wins when two service copies pick the same lead at once."""
    with factory() as s:
        n = s.execute(update(Lead).where(Lead.id == lead_id, Lead.notify_attempts == attempts).values(notify_attempts=attempts + 1)).rowcount
        s.commit()
        return n == 1


def deliver(settings, factory, lead_id: str) -> str | None:
    """Send the notifications for one lead (only the channels that have not succeeded yet) and store the outcome. Returns the new status."""
    with factory() as s:
        lead = s.get(Lead, lead_id)
        if lead is None:
            return None
        attempts, prior = lead.notify_attempts, dict(lead.notify_result or {})
        todo = [c for c, v in prior.items() if v not in ("sent", "skipped") and c != "notify"] or None
        payload = lead_payload(lead, todo)
    if not settings.notify_url:
        with factory() as s:
            s.execute(update(Lead).where(Lead.id == lead_id).values(notify_status="disabled"))
            s.commit()
        return "disabled"
    if notify_client.breaker.blocked():              # notify is known to be down: do not use up one of the lead's attempts on a call that cannot happen
        return None
    if not _claim(factory, lead_id, attempts):
        return None
    result = notify_client.send_lead(settings.notify_url, settings.internal_api_key, payload, settings.notify_timeout_seconds)
    merged = {**{k: v for k, v in prior.items() if k != "notify"}, **(result if result is not None else {"notify": "failed: unreachable"})}
    status = status_of(merged) if result is not None or prior else "failed"
    if result is None and prior:
        status = "partial" if any(v == "sent" for v in prior.values()) else "failed"
    with factory() as s:
        s.execute(update(Lead).where(Lead.id == lead_id).values(notify_status=status, notify_result=merged))
        s.commit()
    return status


class Dispatcher:
    """Runs notifications on their own few threads. When more are waiting than `queue_max`, new ones are not queued: they stay 'pending' in the database and the
    retry sweep sends them (nothing is lost, nobody waits). workers=0 runs each one right after the response in the request's background task (tests)."""

    def __init__(self, run: Callable[[str], object], workers: int, queue_max: int):
        self.run, self.queue_max = run, queue_max
        self._pool = ThreadPoolExecutor(workers, thread_name_prefix="notify") if workers > 0 else None
        self._lock = threading.Lock()
        self.pending = self.deferred = 0

    def submit(self, lead_id: str, background) -> None:
        if self._pool is None:
            background.add_task(self.run, lead_id)
            return
        with self._lock:
            if self.pending >= self.queue_max:
                self.deferred += 1
                return
            self.pending += 1
        self._pool.submit(self._work, lead_id)

    def _work(self, lead_id: str) -> None:
        try:
            self.run(lead_id)
        except Exception:
            log.exception("notification failed for lead %s", lead_id)
        finally:
            with self._lock:
                self.pending -= 1

    def stats(self) -> dict[str, int]:
        return {"pending": self.pending, "deferred_to_sweep": self.deferred}

    def close(self) -> None:
        if self._pool is not None:
            self._pool.shutdown(wait=False, cancel_futures=True)         # whatever is unsent stays 'pending' and is swept at the next start


def sweep(settings, factory, now: datetime | None = None, limit: int = 200) -> dict[str, int]:
    """Retry leads whose notifications failed or never ran (at most `limit` per pass). Returns counts: {'tried': n, 'recovered': n}."""
    now = now or datetime.now(UTC)
    with factory() as s:
        ids = s.scalars(select(Lead.id).where(
            or_(Lead.notify_status == "pending", Lead.notify_status == "failed", Lead.notify_status == "partial"),
            Lead.notify_attempts < settings.renotify_max_attempts, Lead.created_at < now - GRACE, Lead.created_at > now - GIVE_UP_AFTER,
        ).order_by(Lead.created_at).limit(limit)).all()
    tried = recovered = 0
    for lead_id in ids:
        if notify_client.breaker.blocked():          # stop the pass: the rest would be refused as well
            break
        status = deliver(settings, factory, lead_id)
        if status is not None:
            tried += 1
            recovered += status in ("sent", "disabled")
    return {"tried": tried, "recovered": recovered}


async def run_sweeper(settings, factory) -> None:
    while True:
        await asyncio.sleep(settings.renotify_seconds)
        try:
            while True:                                     # a big backlog (after a restart or an outage) is worked off straight away, 200 at a time
                out = await asyncio.to_thread(sweep, settings, factory)
                if out["tried"] < 200:
                    break
        except Exception:                                   # the loop must outlive a bad pass
            log.exception("notification sweep failed")


class SpikeGuard:
    """Tells the team when leads per hour exceed the threshold. Checks at most every `every` seconds, alerts at most once per hour."""

    def __init__(self, threshold: int, every: float = 20.0, clock: Callable[[], float] = time.monotonic):
        self.threshold, self.every, self.clock = threshold, every, clock
        self._last_check: float | None = None
        self._last_alert: float | None = None

    def check(self, settings, factory) -> bool:
        if self.threshold <= 0 or not settings.notify_url:
            return False
        now = self.clock()
        if self._last_check is not None and now - self._last_check < self.every:
            return False
        self._last_check = now
        with factory() as s:
            n = s.scalar(select(func.count()).select_from(Lead).where(Lead.created_at >= datetime.now(UTC) - timedelta(hours=1))) or 0
        if n < self.threshold or (self._last_alert is not None and now - self._last_alert < 3600):
            return False
        self._last_alert = now
        notify_client.send_alert(settings.notify_url, settings.internal_api_key, f"[Weam] Lead spike: {n} requests in the last hour",
                                 f"{n} lead requests arrived in the last hour (alert threshold {self.threshold}). "
                                 "That may be a campaign working or someone submitting junk: check the lead list before replying.",
                                 settings.notify_timeout_seconds)
        return True
