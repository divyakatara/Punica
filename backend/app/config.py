"""Application settings, read from environment variables or backend/.env."""

import logging
import secrets
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BACKEND_DIR / "data"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = "sqlite:///./punica.db"
    jwt_secret: str = ""
    access_token_minutes: int = 60 * 24 * 7
    allowed_origins: str = "http://localhost:5173,http://127.0.0.1:5173"  # comma-separated

    ai_provider: Literal["mock", "gemini", "anthropic"] = "mock"
    gemini_api_key: str = ""
    gemini_model: str = ""
    anthropic_api_key: str = ""
    anthropic_model: str = ""

    # Web Push. Without these, reminders only show while the app is open.
    vapid_public_key: str = ""
    vapid_private_key: str = ""
    vapid_subject: str = ""
    scheduler_enabled: bool = True

    @property
    def cors_origins(self) -> list[str]:
        # Browsers send the origin without a trailing slash, so one pasted with it must still match.
        return [origin.strip().rstrip("/") for origin in self.allowed_origins.split(",") if origin.strip()]

    @property
    def push_configured(self) -> bool:
        return bool(self.vapid_public_key and self.vapid_private_key and self.vapid_subject)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if not settings.jwt_secret:
        # Safe fallback for a first local run: sessions end when the server restarts.
        logging.getLogger("punica").warning("JWT_SECRET is not set; using a temporary secret.")
        settings.jwt_secret = secrets.token_urlsafe(48)
    return settings
