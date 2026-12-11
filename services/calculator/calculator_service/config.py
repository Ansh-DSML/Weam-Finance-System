"""
FILE: services/calculator/calculator_service/config.py
DOES: Calculator settings with the tunable assumptions.
HOLDS: understatement_pct, minutes_per_location_per_month, automation_share,
      pilot_threshold_usd.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="CALC_", env_file=".env", extra="ignore", populate_by_name=True)

    understatement_pct: float = 2.0
    minutes_per_location_per_month: float = 12.0
    automation_share: float = 0.70
    pilot_threshold_usd: float = 50000.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
