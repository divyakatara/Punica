from logging.config import fileConfig

from alembic import context

import app.models  # noqa: F401  (registers every table on Base.metadata)
from app.config import get_settings
from app.db import Base, make_engine

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

url = config.get_main_option("sqlalchemy.url") or get_settings().database_url


def run_migrations() -> None:
    # Foreign keys MUST be off here. To alter a table, SQLite batch mode drops and recreates it,
    # and with enforcement on, dropping `users` cascades away every row that belongs to a user.
    engine = make_engine(url, foreign_keys=False)
    with engine.connect() as connection:
        # render_as_batch lets SQLite perform ALTER TABLE style changes.
        context.configure(connection=connection, target_metadata=Base.metadata, render_as_batch=True)
        with context.begin_transaction():
            context.run_migrations()
            if connection.dialect.name == "sqlite":
                broken = connection.exec_driver_sql("PRAGMA foreign_key_check").fetchall()
                if broken:  # abort rather than leave dangling references behind
                    raise RuntimeError(f"Migration left {len(broken)} broken references: {broken[:5]}")
    engine.dispose()


run_migrations()
