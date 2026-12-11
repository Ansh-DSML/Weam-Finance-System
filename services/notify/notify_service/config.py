"""
FILE: services/notify/notify_service/config.py
DOES: SMTP and Slack settings.
HOLDS: smtp_host/port/user/password, from address, team email, slack webhook.
"""
from functools import lru_cache

from pydantic_settings import SettingsConfigDict
from weam_common.config import CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="NOTIFY_", env_file=".env", extra="ignore", populate_by_name=True)

    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    from_email: str = "hello@weam.local"
    team_email: str = "sales@weam.local"
    slack_webhook_url: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
