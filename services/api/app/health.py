import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel
from redis import Redis, RedisError
from redis.backoff import NoBackoff
from redis.retry import Retry
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.config import get_settings
from app.db import get_engine

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/health", tags=["health"])

CheckResult = Literal["ok", "unavailable"]


class Health(BaseModel):
    status: Literal["ok"] = "ok"


class Readiness(BaseModel):
    database: CheckResult
    redis: CheckResult


def get_redis():
    # No retries: a health check should fail fast instead of hanging.
    client = Redis.from_url(
        get_settings().redis_url.get_secret_value(),
        socket_connect_timeout=3,
        socket_timeout=3,
        retry=Retry(NoBackoff(), 0),
    )
    try:
        yield client
    finally:
        client.close()


@router.get("")
def health() -> Health:
    """The API process is running."""
    return Health()


@router.get("/ready", responses={503: {"model": Readiness}})
def ready(
    response: Response,
    engine: Annotated[Engine, Depends(get_engine)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> Readiness:
    """The API can reach Postgres and Redis."""
    result = Readiness(database="ok", redis="ok")
    # Log only the error type: the message can contain connection details.
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.error("Database check failed: %s", type(error).__name__)
        result.database = "unavailable"
    try:
        redis.ping()
    except RedisError as error:
        logger.error("Redis check failed: %s", type(error).__name__)
        result.redis = "unavailable"
    if "unavailable" in (result.database, result.redis):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return result
