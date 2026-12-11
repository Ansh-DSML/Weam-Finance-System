"""
FILE: services/assistant/assistant_service/config.py
DOES: Settings for the assistant.
HOLDS: anthropic_api_key (optional), model name, max output tokens.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="ASSISTANT_", env_file=".env", extra="ignore", populate_by_name=True)

    anthropic_api_key: str = ""
    model: str = "claude-sonnet-5-5"
    max_tokens: int = 400


@lru_cache
def get_settings() -> Settings:
    return Settings()
