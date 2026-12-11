"""
FILE: services/lead/lead_service/config.py
DOES: Lead service settings.
HOLDS: database_url (Postgres in prod), notify_url (internal URL of notify service, empty
      disables).
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="LEAD_", env_file=".env", extra="ignore", populate_by_name=True)

    database_url: str = "sqlite:///./lead.db"
    notify_url: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
