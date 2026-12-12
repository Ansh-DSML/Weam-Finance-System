"""
FILE: services/lead/lead_service/events.py
DOES: Collects tracking events in memory and writes them to the database in batches, so a traffic spike costs one INSERT per second, not one commit per visitor.
HOLDS: EventBuffer (bounded, thread-safe, counts what it drops), flush() as a single multi-row INSERT, a background flusher run by the app lifespan
      (a request never writes to the database itself while that flusher is running; a full batch just wakes it early),
      funnel() which counts distinct sessions per step (a session counts for a step only if it also did every earlier step), counts(), and report():
      the four numbers to watch (hero completion, CTA split, form completion, calculator use) in one answer.
"""
import asyncio
import contextlib
import logging
import threading
from collections import deque
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, insert, select

from .models import Event
from .schemas import FUNNEL

log = logging.getLogger("lead.events")


class EventBuffer:
    def __init__(self, session_factory, flush_seconds: float = 1.0, batch_size: int = 200, max_buffer: int = 20000):
        self.session_factory = session_factory
        self.flush_seconds, self.batch_size = flush_seconds, batch_size
        self._q: deque[dict] = deque(maxlen=max_buffer)
        self._lock = threading.Lock()
        self.dropped = 0
        self.written = 0
        self.failed = 0
        self._wake: asyncio.Event | None = None            # set while the background flusher runs
        self._loop: asyncio.AbstractEventLoop | None = None

    @property
    def pending(self) -> int:
        return len(self._q)

    def add(self, row: dict) -> None:
        """Never blocks and never raises: a tracking beacon must not be able to hurt the page or the service."""
        with self._lock:
            if self._q.maxlen is not None and len(self._q) == self._q.maxlen:
                self.dropped += 1                       # deque discards the oldest row on append
            self._q.append(row)
            full = len(self._q) >= self.batch_size
        if self.flush_seconds <= 0:
            self.flush()                                    # write-through mode (tests, tiny sites)
        elif full:
            if self._loop is not None and self._wake is not None:
                self._loop.call_soon_threadsafe(self._wake.set)     # let the flusher do it: no request ever waits on the database
            else:
                self.flush()                                # no flusher running (unit tests, scripts): do it inline

    def flush(self) -> int:
        with self._lock:
            rows = [self._q.popleft() for _ in range(min(len(self._q), 5000))]
        if not rows:
            return 0
        try:
            with self.session_factory() as s:
                s.execute(insert(Event), rows)          # one statement, one commit, however many rows
                s.commit()
        except Exception:                               # database down: put the rows back (bounded) and try again next tick
            self.failed += 1
            log.exception("event flush failed; %d rows kept", len(rows))
            with self._lock:
                self._q.extendleft(reversed(rows))
            return 0
        self.written += len(rows)
        return len(rows)

    async def run(self) -> None:
        self._loop, self._wake = asyncio.get_running_loop(), asyncio.Event()
        try:
            while True:
                with contextlib.suppress(TimeoutError):
                    await asyncio.wait_for(self._wake.wait(), timeout=self.flush_seconds)     # a full batch or the timer, whichever is first
                self._wake.clear()
                while self.pending and await asyncio.to_thread(self.flush):
                    pass
        finally:
            self._loop = self._wake = None

    def stats(self) -> dict:
        return {"pending": self.pending, "written": self.written, "dropped": self.dropped, "failed_flushes": self.failed}


@contextlib.asynccontextmanager
async def writer_lifespan(buffer: EventBuffer):
    task = asyncio.create_task(buffer.run()) if buffer.flush_seconds > 0 else None
    try:
        yield
    finally:
        if task:
            task.cancel()
        while buffer.pending and await asyncio.to_thread(buffer.flush):     # last rows go out on shutdown
            pass


def funnel(session_factory, days: int = 7) -> dict:
    since = datetime.now(UTC) - timedelta(days=days)
    with session_factory() as s:
        rows = s.execute(select(Event.name, Event.sid).where(Event.created_at >= since, Event.sid.is_not(None), Event.name.in_(FUNNEL)).distinct()).all()
    by_step: dict[str, set[str]] = {n: set() for n in FUNNEL}
    for name, sid in rows:
        by_step[name].add(sid)
    steps: list[dict] = []
    reached: set[str] | None = None
    prev: int | None = None
    for name in FUNNEL:
        reached = by_step[name] if reached is None else reached & by_step[name]
        pct = None if prev is None else (round(100 * len(reached) / prev, 1) if prev else 0.0)
        steps.append({"step": name, "sessions": len(reached), "any_order": len(by_step[name]), "of_previous_pct": pct})
        prev = len(reached)
    return {"days": days, "steps": steps}


def counts(session_factory, days: int = 7) -> dict:
    """Events per name in the last `days` days: how many were sent and by how many different visitors. (The funnel above only follows the conversion steps; this shows e.g. how many used the calculator.)"""
    since = datetime.now(UTC) - timedelta(days=days)
    with session_factory() as s:
        rows = s.execute(select(Event.name, func.count(), func.count(func.distinct(Event.sid))).where(Event.created_at >= since).group_by(Event.name)).all()
    return {"days": days, "events": {name: {"count": n, "sessions": sessions} for name, n, sessions in rows}}


REPORT_EVENTS = ("hero_view", "hero_complete", "cta_click", "form_start", "form_error", "lead_submitted", "calc_used", "sandbox_run", "assistant_question")


def _pct(part: int, whole: int) -> float | None:
    return round(100 * part / whole, 1) if whole else None


def report(session_factory, days: int = 7, max_rows: int = 200_000) -> dict:
    """The four dashboards the plan asks for, from the events of the last `days` days (only visitors who accepted usage counts ever appear here).
    Rates are of distinct sessions and are None, never 0, when nobody could have done the step. `truncated` says the row cap was hit, so the numbers are a lower bound."""
    since = datetime.now(UTC) - timedelta(days=days)
    with session_factory() as s:
        rows = s.execute(select(Event.name, Event.sid, Event.props).where(Event.created_at >= since, Event.name.in_(REPORT_EVENTS)).limit(max_rows)).all()
    sids: dict[str, set[str]] = {n: set() for n in REPORT_EVENTS}
    counts_by_name: dict[str, int] = dict.fromkeys(REPORT_EVENTS, 0)
    cta: dict[str, dict] = {}
    for name, sid, props in rows:
        counts_by_name[name] += 1
        if sid:
            sids[name].add(sid)
        if name == "cta_click":
            which = str((props or {}).get("cta") or "unknown")[:20]
            entry = cta.setdefault(which, {"clicks": 0, "by_where": {}})
            entry["clicks"] += 1
            where = str((props or {}).get("where") or "unknown")[:40]
            entry["by_where"][where] = entry["by_where"].get(where, 0) + 1
    total_clicks = sum(e["clicks"] for e in cta.values())
    viewed, completed = sids["hero_view"], sids["hero_complete"] & sids["hero_view"]
    started, submitted = sids["form_start"], sids["lead_submitted"] & sids["form_start"]
    return {
        "days": days,
        "truncated": len(rows) >= max_rows,
        "hero": {"viewed": len(viewed), "completed": len(completed), "completion_rate_pct": _pct(len(completed), len(viewed))},
        "cta_split": {
            "total_clicks": total_clicks,
            "by_cta": {k: {"clicks": v["clicks"], "share_pct": _pct(v["clicks"], total_clicks),
                           "top_places": dict(sorted(v["by_where"].items(), key=lambda kv: -kv[1])[:5])} for k, v in sorted(cta.items())},
        },
        "forms": {"started": len(started), "submitted": len(submitted), "completion_rate_pct": _pct(len(submitted), len(started)),
                  "error_events": counts_by_name["form_error"], "sessions_with_cta_click": len(sids["cta_click"]),
                  "cta_to_form_start_pct": _pct(len(sids["cta_click"] & started), len(sids["cta_click"]))},
        "calculator": {"uses": counts_by_name["calc_used"], "sessions": len(sids["calc_used"]), "of_hero_viewers_pct": _pct(len(sids["calc_used"] & viewed), len(viewed)),
                       "sandbox_runs": counts_by_name["sandbox_run"], "assistant_questions": counts_by_name["assistant_question"]},
    }
