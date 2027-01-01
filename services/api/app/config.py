from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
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

    # How sign-in codes are sent. "console" prints them, and only works locally.
    code_delivery: Literal["whatsapp", "email", "console"] | None = None
    # Keys the hashes of sign-in codes. At least 32 random characters.
    auth_secret: SecretStr | None = None
    # Shared with the web app, so the API can trust the visitor's IP address it passes on.
    web_api_key: SecretStr | None = None

    whatsapp_token: SecretStr | None = None
    whatsapp_phone_id: str | None = None
    whatsapp_code_template: str = "sign_in_code"
    whatsapp_code_language: str = "en_GB"
    whatsapp_api_version: str = "v27.0"
    email_api_key: SecretStr | None = None
    email_from: str | None = None

    # Per seat, in pence and including VAT. Copied onto each show time when it opens.
    booking_fee_minor: int | None = Field(default=None, ge=0)

    # Stripe's secret key and webhook signing secret.
    payment_secret_key: SecretStr | None = None
    payment_webhook_secret: SecretStr | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()
