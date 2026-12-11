"""
FILE: services/common/weam_common/config.py
DOES: Base settings class every service extends.
HOLDS: Environment-driven fields with safe dev defaults: env, log_level, hmac_secret,
      internal_api_key. Aliased so they are read without a service prefix.
"""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class CommonSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", populate_by_name=True)

    env: str = Field("dev", validation_alias="ENV")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")
    hmac_secret: str = Field("dev-hmac-secret", validation_alias="HMAC_SECRET")
    internal_api_key: str = Field("dev-internal-key", validation_alias="INTERNAL_API_KEY")
