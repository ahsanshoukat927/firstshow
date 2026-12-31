from pathlib import Path

from alembic import command
from alembic.config import Config


def test_migrations_apply_and_match_the_models():
    config = Config(Path(__file__).parents[1] / "alembic.ini")
    command.upgrade(config, "head")
    command.check(config)
