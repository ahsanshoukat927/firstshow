from alembic import command
from alembic.config import Config


def test_migrations_apply_and_match_the_models(migrated: None, alembic_config: Config):
    command.check(alembic_config)
