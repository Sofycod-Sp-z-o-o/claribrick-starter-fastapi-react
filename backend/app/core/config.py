"""Settings: every value comes from an environment variable (see .env.example); the defaults are safe for development."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=("../.env", ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = "postgresql+psycopg://starter:starter@localhost:5432/starter"
    log_level: str = "INFO"
    session_cookie_name: str = "starter_session"
    session_ttl_hours: int = 8
    cookie_secure: bool = True
    login_max_failures: int = 5
    login_window_seconds: int = 300
    trusted_proxy_count: int = 0
    static_dir: str = "static"
    seed_admin_email: str = "admin@example.com"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
