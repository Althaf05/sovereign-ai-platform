from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings. Every variable is prefixed SOVEREIGNAI_."""

    model_config = SettingsConfigDict(
        env_prefix="SOVEREIGNAI_",
        env_file=".env",
        extra="ignore",
    )

    environment: Literal["dev", "test", "prod"] = "dev"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    default_provider: Literal["mock"] = "mock"
    opa_url: str = "http://localhost:8181"
    opa_timeout_seconds: float = 0.5


@lru_cache
def get_settings() -> Settings:
    return Settings()
