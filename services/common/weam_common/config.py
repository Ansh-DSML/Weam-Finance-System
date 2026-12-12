"""
FILE: services/common/weam_common/config.py
DOES: Base settings class every service extends.
HOLDS: Environment-driven fields with safe dev defaults: env, log_level, hmac_secret,
      internal_api_key. Aliased so they are read without a service prefix. ENV_FILES finds the
      root .env from any working directory (override with WEAM_ENV_FILE; empty = read none, used
      by tests). In prod/production/staging the service refuses to start with default or short secrets.
"""
import os
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"
WEAK_SECRETS = {"", "change-me", "dev-hmac-secret", "dev-internal-key"}
PROTECTED_ENVS = {"prod", "production", "staging"}
MIN_SECRET_LENGTH = 24


def _env_files() -> tuple[str, ...] | None:
    override = os.environ.get("WEAM_ENV_FILE")
    if override is not None:
        return (override,) if override else None
    return (".env", str(ROOT_ENV))


ENV_FILES = _env_files()


def weak_secret_names(**secrets: str) -> list[str]:
    """Names (never values) of the secrets that are default, empty or too short."""
    return [n for n, v in secrets.items() if v in WEAK_SECRETS or len(v) < MIN_SECRET_LENGTH]


class CommonSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    env: str = Field("dev", validation_alias="ENV")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")
    hmac_secret: str = Field("dev-hmac-secret", validation_alias="HMAC_SECRET")
    internal_api_key: str = Field("dev-internal-key", validation_alias="INTERNAL_API_KEY")

    @model_validator(mode="after")
    def _no_default_secrets_in_protected_envs(self):
        if self.env.strip().lower() in PROTECTED_ENVS:
            bad = weak_secret_names(HMAC_SECRET=self.hmac_secret, INTERNAL_API_KEY=self.internal_api_key)
            if bad:
                # RuntimeError (not ValueError) so pydantic does not echo the offending values into the traceback.
                raise RuntimeError(f"refusing to start with ENV={self.env}: weak or default secret(s): {', '.join(bad)}")
        return self
