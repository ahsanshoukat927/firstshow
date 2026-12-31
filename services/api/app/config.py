from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Read from environment variables, or from the .env file at the repo root."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_ignore_empty=True, extra="ignore")

    # SecretStr keeps passwords inside these URLs out of logs and error messages.
    database_url: SecretStr
    redis_url: SecretStr

    # Production unless told otherwise, so local-only commands refuse to run by default.
    app_env: Literal["local", "staging", "production"] = "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
