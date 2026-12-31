from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Read from environment variables, or from the .env file at the repo root."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_ignore_empty=True, extra="ignore")

    # SecretStr keeps passwords inside these URLs out of logs and error messages.
    database_url: SecretStr
    redis_url: SecretStr


@lru_cache
def get_settings() -> Settings:
    return Settings()
