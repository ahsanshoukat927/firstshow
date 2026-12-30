from alembic import context

from app.db import Base, get_engine

# Import each models module here so autogenerate can see its tables.

if context.is_offline_mode():
    raise SystemExit("Offline migrations are not set up. Run against a database.")

with get_engine().connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
