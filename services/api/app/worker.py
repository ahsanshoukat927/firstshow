"""Celery app for timed jobs. Jobs are added with the features that need them."""

from celery import Celery

from app.config import get_settings

celery_app = Celery("firstshow", broker=get_settings().redis_url.get_secret_value())
celery_app.conf.update(
    enable_utc=True,
    timezone="UTC",
    broker_connection_retry_on_startup=True,
)
