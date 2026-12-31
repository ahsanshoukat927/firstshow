"""Sends sign-in codes. CODE_DELIVERY chooses how: whatsapp, email or console."""

import logging
from typing import Annotated, Protocol

import httpx
from fastapi import Depends

from app.config import Settings, get_settings
from app.contacts import Contact, ContactKind

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 10


class DeliveryError(Exception):
    """The code was not sent."""


class CodeSender(Protocol):
    def send(self, contact: Contact, code: str) -> None:
        """Raises DeliveryError if the code could not be sent."""


class ConsoleSender:
    """Prints codes in the terminal, for local use only."""

    def send(self, contact: Contact, code: str) -> None:
        print(f"\n  Sign-in code for {contact!r}: {code}\n", flush=True)


def post(service: str, url: str, token: str, body: dict) -> None:
    try:
        response = httpx.post(
            url, json=body, headers={"Authorization": f"Bearer {token}"}, timeout=TIMEOUT_SECONDS
        )
        response.raise_for_status()
    except httpx.HTTPStatusError as error:
        # Not the reply itself: it can repeat the phone number.
        logger.error("%s refused a sign-in code: HTTP %s", service, error.response.status_code)
        raise DeliveryError from None
    except httpx.HTTPError as error:
        logger.error("%s could not be reached: %s", service, type(error).__name__)
        raise DeliveryError from None


class WhatsAppSender:
    """WhatsApp Cloud API, with an approved authentication template that has a copy button."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, contact: Contact, code: str) -> None:
        settings = self.settings
        code_parameter = [{"type": "text", "text": code}]
        post(
            "WhatsApp",
            f"https://graph.facebook.com/{settings.whatsapp_api_version}"
            f"/{settings.whatsapp_phone_id}/messages",
            settings.whatsapp_token.get_secret_value(),
            {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": contact.value,
                "type": "template",
                "template": {
                    "name": settings.whatsapp_code_template,
                    "language": {"code": settings.whatsapp_code_language},
                    "components": [
                        {"type": "body", "parameters": code_parameter},
                        {
                            "type": "button",
                            "sub_type": "url",
                            "index": "0",
                            "parameters": code_parameter,
                        },
                    ],
                },
            },
        )


class EmailSender:
    """Email through Resend."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, contact: Contact, code: str) -> None:
        post(
            "Resend",
            "https://api.resend.com/emails",
            self.settings.email_api_key.get_secret_value(),
            {
                "from": self.settings.email_from,
                "to": [contact.value],
                "subject": "Your FirstShow code",
                "text": f"Your FirstShow code is {code}. It expires in 10 minutes.\n\n"
                "If you didn't ask for it, you can ignore this email.",
            },
        )


Senders = dict[ContactKind, CodeSender]


def get_senders(settings: Annotated[Settings, Depends(get_settings)]) -> Senders:
    """What codes can be sent to. The first kind is the one fans are asked for."""
    has_email = bool(settings.email_api_key and settings.email_from)
    match settings.code_delivery:
        case "console" if settings.app_env == "local":
            return {"phone": ConsoleSender(), "email": ConsoleSender()}
        case "whatsapp" if settings.whatsapp_token and settings.whatsapp_phone_id:
            senders: Senders = {"phone": WhatsAppSender(settings)}
            # Fans who joined by email must still be able to sign in.
            return senders | ({"email": EmailSender(settings)} if has_email else {})
        case "email" if has_email:
            return {"email": EmailSender(settings)}
    raise RuntimeError(
        "Set CODE_DELIVERY to whatsapp (with WHATSAPP_TOKEN and WHATSAPP_PHONE_ID), "
        "email (with EMAIL_API_KEY and EMAIL_FROM), or console (only with APP_ENV=local)."
    )


def check_settings(settings: Settings) -> None:
    get_senders(settings)
    if not settings.auth_secret or len(settings.auth_secret.get_secret_value()) < 32:
        raise RuntimeError("Set AUTH_SECRET to at least 32 random characters.")
    if settings.app_env != "local" and not settings.web_api_key:
        raise RuntimeError("Set WEB_API_KEY, here and in the web app.")
