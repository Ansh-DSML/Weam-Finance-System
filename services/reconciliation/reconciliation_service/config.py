"""
FILE: services/reconciliation/reconciliation_service/config.py
DOES: Settings.
HOLDS: Default tolerance percent and the demo limits: most units one request may carry, largest csv text accepted. The sandbox is public, so both are small.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="RECON_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    default_tolerance_pct: float = 1.0
    max_units: int = 500
    max_csv_bytes: int = 200_000


@lru_cache
def get_settings() -> Settings:
    return Settings()
