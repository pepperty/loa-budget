from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    database_url: str = "sqlite:///./app.db"

    line_login_channel_id: str | None = None
    app_jwt_secret: str = "change-me"
    allowed_origins: str = "*"

    line_channel_secret: str | None = None
    line_channel_access_token: str | None = None

    linepay_channel_id: str | None = None
    linepay_channel_secret: str | None = None
    linepay_base_url: str = "https://sandbox-api-pay.line.me"
    linepay_confirm_url: str | None = None
    linepay_cancel_url: str | None = None

    subscription_duration_days: int = 30

    def cors_origins(self) -> List[str]:
        if self.allowed_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

