from alembic import context

from app import models  # noqa: F401  Autogenerate can only see tables that are imported.
from app.db import Base, get_engine

if context.is_offline_mode():
    raise SystemExit("Offline migrations are not set up. Run against a database.")

with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
