"""
FILE: services/integrations/integrations_service/config.py
DOES: Settings: where the catalogue file is.
HOLDS: data_file path (overridable for tests).
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings

DEFAULT_FILE = Path(__file__).resolve().parent.parent / "data" / "integrations.json"


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="INTEGRATIONS_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    data_file: str = str(DEFAULT_FILE)


@lru_cache
def get_settings() -> Settings:
    return Settings()
