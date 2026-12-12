"""
FILE: services/lead/lead_service/config.py
DOES: Lead service settings.
HOLDS: database_url (Postgres in prod), notify_url (internal URL of notify service, empty disables), the tracking-event writer knobs, duplicate-submit
      window, data retention periods, notification workers and retry sweep, and the leads-per-hour alert threshold.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="LEAD_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    database_url: str = "sqlite:///./lead.db"
    notify_url: str = ""
    events_flush_seconds: float = 1.0     # 0 = write each event straight away (tests, tiny sites)
    events_batch_size: int = 200          # flush early when this many are waiting
    events_buffer_max: int = 20000        # hard bound: beyond this the oldest events are dropped and counted, never blocking visitors
    dedupe_minutes: int = 10              # same email + same form inside this window counts as one request (double click, retry); 0 = off
    retention_months: int = 24            # leads older than this are deleted by `python -m lead_service.retention`
    events_retention_days: int = 90       # tracking events older than this are deleted by the same job
    renotify_seconds: float = 60.0        # how often unsent notifications are retried; 0 = never (tests)
    renotify_max_attempts: int = 5        # after this many tries a lead stays "failed" for a human to look at
    notify_workers: int = 4               # threads that send notifications; 0 = right after the response, on a request thread (tests)
    notify_queue_max: int = 1000          # waiting notifications beyond this are left for the retry sweep
    notify_timeout_seconds: float = 15.0  # the visitor already has their answer, so the background call may wait
    spike_per_hour: int = 30              # alert the team when more leads than this arrive in one hour; 0 = off
    spike_check_seconds: float = 20.0     # the hourly count is looked up at most this often (one cheap indexed query)


@lru_cache
def get_settings() -> Settings:
    return Settings()
