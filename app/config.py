from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from environment variables, then from a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://publish:publish@127.0.0.1:5433/publish"
    # Callers send this in the X-API-Key header. No default: it must be set.
    api_key: str | None = None

    # "fake" needs nothing. "anthropic" calls a real model and needs ANTHROPIC_API_KEY.
    caption_provider: Literal["fake", "anthropic"] = "fake"
    caption_model: str = "claude-haiku-5-5"
    anthropic_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
