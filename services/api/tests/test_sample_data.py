from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import get_session
from app.main import app
from app.models import Film, Pledge, User
from app.sample_data import check_is_local, load, reset
from tests.factories import make_film

LOCAL = "postgresql+psycopg://x:x@127.0.0.1:5433/x"
REMOTE = "postgresql+psycopg://x:x@db.example.com/x"


def settings(**values) -> Settings:
    return Settings(_env_file=None, redis_url="redis://127.0.0.1", **values)


@pytest.mark.parametrize(
    ("app_env", "url"),
    [
        ("production", LOCAL),
        ("staging", LOCAL),
        ("local", REMOTE),
        ("local", LOCAL + "?host=db.example.com"),
    ],
)
def test_refuses_to_run_unless_everything_is_local(app_env: str, url: str):
    with pytest.raises(SystemExit, match="not loaded"):
        check_is_local(settings(app_env=app_env, database_url=url))


def test_the_app_assumes_production_unless_told_otherwise(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    assert settings(database_url=LOCAL).app_env == "production"
    check_is_local(settings(app_env="local", database_url=LOCAL))


def test_loading_again_replaces_sample_rows_and_keeps_others(db: Session):
    mine = make_film(db)

    def counts():
        return [db.scalar(select(func.count()).select_from(m)) for m in (Film, User, Pledge)]

    reset(db)
    before = counts()
    load(db, datetime.now(UTC))
    loaded = counts()
    reset(db)
    assert counts() == before
    load(db, datetime.now(UTC))
    assert counts() == loaded
    assert db.scalar(select(Film.slug).where(Film.id == mine.id)) == mine.slug


def test_sample_films_show_every_fill_level(db: Session):
    reset(db)
    load(db, datetime.now(UTC))
    app.dependency_overrides[get_session] = lambda: db
    try:
        client = TestClient(app)
        films = {
            city: {
                f["slug"]: f
                for f in client.get("/v1/films", params={"city": city}).json()
                if f["slug"].startswith("sample-")
            }
            for city in ("birmingham", "london")
        }
    finally:
        app.dependency_overrides.clear()

    def closest(city: str, slug: str) -> tuple[int, int, int]:
        show = films[city][slug]["closest_show_time"]
        return show["seats_pledged"], show["target_seats"], show["fan_count"]

    assert closest("birmingham", "sample-chai-at-midnight") == (93, 150, 41)
    assert closest("birmingham", "sample-kabaddi-nights") == (0, 80, 0)
    assert films["birmingham"]["sample-the-last-rickshaw"]["pledges_open_at"]
    assert closest("london", "sample-chai-at-midnight") == (114, 120, 52)
    assert films["london"]["sample-the-last-rickshaw"]["is_booked"]
    assert all(f["title"].startswith("[SAMPLE]") for c in films.values() for f in c.values())
    assert "sample-paper-kites" not in films["birmingham"]
