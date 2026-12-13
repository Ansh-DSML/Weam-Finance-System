"""
FILE: services/calculator/calculator_service/config.py
DOES: Calculator settings with the tunable assumptions.
HOLDS: expected understatement_pct, minutes_per_location_per_month, automation_share and pilot_threshold_usd, plus the low/high ends of the range shown to
      visitors (understatement 0.5-1.5 %, automation 50-85 %). All are assumptions until a pilot confirms them (docs/CLAIMS_REGISTER.md rows 1, 14 and 22-24, docs/CALCULATOR_ASSUMPTIONS.md);
      the service refuses to start if low is above expected or expected above high.
"""
from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="CALC_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    understatement_pct: float = 1.0
    understatement_low_pct: float = 0.5
    understatement_high_pct: float = 1.5
    minutes_per_location_per_month: float = 12.0
    automation_share: float = 0.70
    automation_share_low: float = 0.50
    automation_share_high: float = 0.85
    pilot_threshold_usd: float = 50000.0

    @model_validator(mode="after")
    def _ranges_make_sense(self):
        if not self.understatement_low_pct <= self.understatement_pct <= self.understatement_high_pct:
            raise ValueError("CALC_UNDERSTATEMENT_LOW_PCT <= CALC_UNDERSTATEMENT_PCT <= CALC_UNDERSTATEMENT_HIGH_PCT must hold")
        if not 0 < self.automation_share_low <= self.automation_share <= self.automation_share_high <= 1:
            raise ValueError("0 < CALC_AUTOMATION_SHARE_LOW <= CALC_AUTOMATION_SHARE <= CALC_AUTOMATION_SHARE_HIGH <= 1 must hold")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
