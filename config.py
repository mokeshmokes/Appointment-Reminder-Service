"""
Centralized configuration — reads every setting from .env via pydantic-settings.
Import `settings` anywhere in the project instead of calling os.getenv() directly.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str

    # ── Email (SMTP) ──────────────────────────────────────────────────────────
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: str = ""
    EMAIL_PASSWORD: str = ""
    EMAIL_FROM: str = ""

    # ── Twilio SMS / WhatsApp (optional) ─────────────────────────────────────
    # Supports two naming conventions — set either pair in .env:
    #   Standard:  TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN
    #   Short:     TWILIO_SID + TWILIO_AUTH
    TWILIO_ACCOUNT_SID: Optional[str] = None   # standard name
    TWILIO_AUTH_TOKEN: Optional[str] = None    # standard name
    TWILIO_SID: Optional[str] = None           # short alias
    TWILIO_AUTH: Optional[str] = None          # short alias
    TWILIO_FROM_NUMBER: Optional[str] = None
    TWILIO_WHATSAPP_FROM: str = "whatsapp:+14155238886"  # Twilio sandbox default

    @property
    def twilio_sid(self) -> Optional[str]:
        """Return whichever SID key is set (standard name takes priority)."""
        return self.TWILIO_ACCOUNT_SID or self.TWILIO_SID

    @property
    def twilio_auth(self) -> Optional[str]:
        """Return whichever auth token key is set (standard name takes priority)."""
        return self.TWILIO_AUTH_TOKEN or self.TWILIO_AUTH

    # ── Scheduler ─────────────────────────────────────────────────────────────
    REMINDER_INTERVAL_SECONDS: int = 10       # how often the scheduler runs
    REMINDER_LEAD_MINUTES: int = 30           # how many minutes before appointment

    # ── App ───────────────────────────────────────────────────────────────────
    APP_TIMEZONE: str = "UTC"                 # e.g. "Asia/Kolkata"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        extra = "ignore"                      # ignore unknown keys in .env


# Single shared instance — import this everywhere
settings = Settings()
