"""Celery app for timed jobs. The worker runs them; Celery beat starts them on time."""

from celery import Celery
from sqlalchemy.orm import Session

from app.cards import close_unfinished_setups, remove_unused_cards
from app.config import get_settings
from app.db import get_engine
from app.payments import get_card_provider

EVERY_SECONDS = 300

celery_app = Celery("firstshow", broker=get_settings().redis_url.get_secret_value())
celery_app.conf.update(
    enable_utc=True,
    timezone="UTC",
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "remove-unused-cards": {
            "task": "remove_unused_cards",
            "schedule": EVERY_SECONDS,
            # If the worker was off, don't run a backlog of these.
            "options": {"expires": EVERY_SECONDS},
        }
    },
)


@celery_app.task(name="remove_unused_cards", ignore_result=True)
def remove_unused_cards_task() -> None:
    """Safe to run twice, or twice at once."""
    provider = get_card_provider()
    if provider is None:
        return
    with Session(get_engine()) as db:
        close_unfinished_setups(db, provider)
        remove_unused_cards(db, provider)
