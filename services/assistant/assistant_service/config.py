"""
FILE: services/assistant/assistant_service/config.py
DOES: Settings for the assistant.
HOLDS: anthropic_api_key (optional; empty = demo mode), model name, max output tokens, and the live-mode limits: timeout, calls per day, calls in flight, answer cache lifetime.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="ASSISTANT_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    anthropic_api_key: str = ""
    model: str = "claude-sonnet-5-5"
    max_tokens: int = 400
    live_timeout_s: float = 8.0            # a model call that takes longer is dropped and the visitor gets the polite fallback
    live_daily_cap: int = 2000             # model calls per UTC day per process (cache hits do not count): the bill cannot run away
    live_max_concurrent: int = 6           # model calls in flight at once; more are answered at once with the fallback instead of queueing
    live_cache_ttl_s: int = 3600           # the same question gets the same validated answer for this long without a second call


@lru_cache
def get_settings() -> Settings:
    return Settings()
