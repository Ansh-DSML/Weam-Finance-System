"""
FILE: services/assistant/assistant_service/live.py
DOES: The limits around the paid model call, so a busy day or a broken provider can neither run up a bill nor slow the site down.
HOLDS: LiveGate: an answer cache (same question, same answer, no second call), a daily call cap, at most N calls in flight (the rest are told "busy" at once instead of queueing),
      and a circuit breaker (three provider failures in a row pause live calls for a minute). All state is per process; a thread lock guards it because endpoints run in a thread pool.
"""
import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from datetime import UTC, date, datetime
from typing import Any

BREAKER_FAILURES = 3
BREAKER_COOLDOWN_S = 60.0
CACHE_MAX = 300


class LiveGate:
    def __init__(self, settings, clock: Callable[[], float] = time.monotonic, today: Callable[[], date] = lambda: datetime.now(UTC).date()):
        self.s, self.clock, self.today = settings, clock, today
        self.lock = threading.Lock()
        self.cache: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self.day, self.calls_today = today(), 0
        self.inflight, self.failures, self.open_until = 0, 0, 0.0

    def cached(self, key: str) -> Any | None:
        with self.lock:
            hit = self.cache.get(key)
            if hit and hit[0] > self.clock():
                self.cache.move_to_end(key)
                return hit[1]
            self.cache.pop(key, None)
            return None

    def store(self, key: str, value: Any) -> None:
        with self.lock:
            self.cache[key] = (self.clock() + self.s.live_cache_ttl_s, value)
            self.cache.move_to_end(key)
            while len(self.cache) > CACHE_MAX:
                self.cache.popitem(last=False)

    def enter(self) -> str | None:
        """Reserve a model call. Returns None when allowed, otherwise why not: daily_cap, breaker_open or busy."""
        with self.lock:
            if self.today() != self.day:
                self.day, self.calls_today = self.today(), 0
            if self.calls_today >= self.s.live_daily_cap:
                return "daily_cap"
            if self.open_until > self.clock():
                return "breaker_open"
            if self.inflight >= self.s.live_max_concurrent:
                return "busy"
            self.inflight += 1
            self.calls_today += 1
            return None

    def leave(self, provider_ok: bool) -> None:
        with self.lock:
            self.inflight = max(0, self.inflight - 1)
            if provider_ok:
                self.failures = 0
            else:
                self.failures += 1
                if self.failures >= BREAKER_FAILURES:
                    self.open_until = self.clock() + BREAKER_COOLDOWN_S
