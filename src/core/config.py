from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration, overridable via ``APP_*`` environment variables or a .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    title: str = "Random nums generator"
    version: str = "1.0.0"
    debug: bool = False

    # CORS: list of allowed origins for the browser frontend.
    # In .env pass JSON, e.g. APP_CORS_ORIGINS='["https://example.com"]'
    cors_origins: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:8080"]
    )

    # Generation guard rails.
    max_count: int = 1_000
    min_bound: int = -1_000_000_000
    max_bound: int = 1_000_000_000

    # In-memory history ring buffer size.
    history_size: int = 50

    # Per-IP rate limiting (sliding 60s window).
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
