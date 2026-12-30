from fastapi.testclient import TestClient
from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry
from sqlalchemy import create_engine

from app.db import get_engine
from app.health import get_redis
from app.main import app

client = TestClient(app)


def test_health_is_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_reaches_real_postgres_and_redis():
    response = client.get("/health/ready")
    assert response.status_code == 200, response.json()
    assert response.json() == {"database": "ok", "redis": "ok"}


def test_ready_returns_503_when_services_are_down():
    # Port 1 is never listening.
    app.dependency_overrides[get_engine] = lambda: create_engine(
        "postgresql+psycopg://x@127.0.0.1:1/x", connect_args={"connect_timeout": 1}
    )
    app.dependency_overrides[get_redis] = lambda: Redis(
        host="127.0.0.1", port=1, socket_connect_timeout=1, retry=Retry(NoBackoff(), 0)
    )
    try:
        response = client.get("/health/ready")
    finally:
        app.dependency_overrides.clear()
    assert response.status_code == 503
    assert response.json() == {"database": "unavailable", "redis": "unavailable"}
