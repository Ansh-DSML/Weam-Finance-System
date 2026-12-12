"""
FILE: services/notify/notify_service/config.py
DOES: SMTP, Slack, CRM and routing settings of the notify service.
HOLDS: smtp_host/port/user/password, from address, team emails (one default, optional per size tier), slack webhook, HubSpot token and base URL,
      and the booking link (WEAM_BOOKING_URL, shared with WordPress) that the acknowledgement email offers.
"""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import SettingsConfigDict
from weam_common.config import ENV_FILES, CommonSettings


class Settings(CommonSettings):
    model_config = SettingsConfigDict(env_prefix="NOTIFY_", env_file=ENV_FILES, extra="ignore", populate_by_name=True)

    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    from_email: str = "hello@weam.local"
    team_email: str = "sales@weam.local"
    team_email_smb: str = ""                  # leads with 100 or fewer locations (full_system); empty = team_email
    team_email_enterprise: str = ""           # leads with over 100 locations (overlay); empty = team_email
    slack_webhook_url: str = ""
    hubspot_token: str = ""                   # HubSpot private-app token; empty = no CRM push
    hubspot_base_url: str = "https://api.hubapi.com"
    booking_url: str = Field("", validation_alias="WEAM_BOOKING_URL")


@lru_cache
def get_settings() -> Settings:
    return Settings()
