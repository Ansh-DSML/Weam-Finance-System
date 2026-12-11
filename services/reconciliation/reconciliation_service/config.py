"""
FILE: services/reconciliation/reconciliation_service/config.py
DOES: Settings.
HOLDS: Default tolerance percent.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="RECON_", env_file=".env", extra="ignore", populate_by_name=True)

    default_tolerance_pct: float = 1.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
