"""Talks to Stripe. Cards are only saved here (SetupIntents); nothing is charged.

Card numbers go from the fan's browser straight to Stripe and never reach this API.
"""

import json
import logging
import uuid
from dataclasses import dataclass
from functools import lru_cache

import stripe

from app.config import Settings, get_settings

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 5


class PaymentError(Exception):
    """Stripe refused a request or could not be reached."""


class BadSignature(Exception):
    """The webhook was not sent by Stripe."""


@dataclass(frozen=True)
class CardSetup:
    id: str
    status: str
    client_secret: str
    card_id: str | None

    @property
    def is_finished(self) -> bool:
        return self.status in ("succeeded", "processing")


@dataclass(frozen=True)
class Card:
    id: str
    # None once it is removed.
    customer_id: str | None
    brand: str
    last4: str


def check_payment_settings(settings: Settings) -> None:
    key, secret = settings.payment_secret_key, settings.payment_webhook_secret
    if settings.app_env != "local" and not (key and secret):
        raise RuntimeError("Set PAYMENT_SECRET_KEY and PAYMENT_WEBHOOK_SECRET.")
    if key and settings.app_env != "production":
        if not key.get_secret_value().startswith(("sk_test_", "rk_test_")):
            raise RuntimeError("Use a Stripe test key. Live keys only work in production.")


def call(action, *args):
    try:
        return action(*args)
    except stripe.StripeError as error:
        # Not the message: it can repeat what was sent.
        logger.error(
            "Stripe request failed: %s %s (%s)",
            type(error).__name__,
            error.code,
            error.request_id,
        )
        raise PaymentError from None


def read_setup(setup: stripe.SetupIntent) -> CardSetup:
    return CardSetup(setup.id, setup.status, setup.client_secret, setup.payment_method)


class CardProvider:
    def __init__(self, secret_key: str, webhook_secret: str | None) -> None:
        self.api = stripe.StripeClient(
            secret_key,
            http_client=stripe.RequestsClient(timeout=TIMEOUT_SECONDS),
            max_network_retries=1,
        ).v1
        self.webhook_secret = webhook_secret

    def create_customer(self, user_id: uuid.UUID) -> str:
        """Only our own id is sent: nothing that says who the fan is."""
        return call(
            self.api.customers.create,
            {"metadata": {"user_id": str(user_id)}},
            {"idempotency_key": f"customer-{user_id}"},
        ).id

    def create_setup(self, customer_id: str, pledge_id: uuid.UUID, replaces: str | None):
        setup = call(
            self.api.setup_intents.create,
            {
                "customer": customer_id,
                # Apple Pay and Google Pay count as cards.
                "allowed_payment_method_types": ["card"],
                "usage": "off_session",
                "metadata": {"pledge_id": str(pledge_id)},
            },
            {"idempotency_key": f"setup-{pledge_id}-{replaces or 'first'}"},
        )
        return read_setup(setup)

    def get_setup(self, setup_id: str) -> CardSetup:
        return read_setup(call(self.api.setup_intents.retrieve, setup_id))

    def cancel_setup(self, setup_id: str) -> None:
        call(self.api.setup_intents.cancel, setup_id)

    def get_card(self, card_id: str) -> Card:
        found = call(self.api.payment_methods.retrieve, card_id)
        return Card(found.id, found.customer, found.card.brand, found.card.last4)

    def remove_card(self, card_id: str) -> None:
        """Also succeeds if the card was already removed."""
        try:
            self.api.payment_methods.detach(card_id)
        except stripe.InvalidRequestError as error:
            if error.code != "resource_missing" and self.get_card(card_id).customer_id:
                raise PaymentError from None
        except stripe.StripeError as error:
            logger.error("Could not remove a card: %s", type(error).__name__)
            raise PaymentError from None

    def read_event(self, body: bytes, signature: str | None) -> dict:
        """Raises BadSignature unless Stripe signed exactly these bytes, recently."""
        if not self.webhook_secret:
            raise PaymentError
        try:
            stripe.Webhook.construct_event(body, signature, self.webhook_secret)
        except ValueError, stripe.SignatureVerificationError:
            raise BadSignature from None
        return json.loads(body)


@lru_cache
def get_card_provider() -> CardProvider | None:
    settings = get_settings()
    check_payment_settings(settings)
    if not settings.payment_secret_key:
        return None
    secret = settings.payment_webhook_secret
    return CardProvider(
        settings.payment_secret_key.get_secret_value(), secret and secret.get_secret_value()
    )
