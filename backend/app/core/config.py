from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration sourced only from environment variables."""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file=(".env", "../.env"),
        extra="ignore",
    )

    service_name: str = "digital-growth-os-api"
    environment: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str | None = None
    cors_allowed_origins: list[str] = Field(default_factory=list)
    auth_secret: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
