from logging.config import fileConfig

from alembic import context

import app.models  # noqa: F401  (registers every table on Base.metadata)
from app.config import get_settings
from app.db import Base, make_engine

config = context.config
if config.config_file_name:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

url = config.get_main_option("sqlalchemy.url") or get_settings().database_url


def lock_out_public_api(connection) -> None:
    """Turn on row-level security, with no policies, for every table.

    Hosts such as Supabase can serve tables over a public web API. With this on, that API can
    read nothing. The app connects as the tables' owner, which row-level security does not limit.
    Run after every migration so new tables are covered.
    """
    open_tables = connection.exec_driver_sql(
        "SELECT tablename FROM pg_tables WHERE schemaname = current_schema() AND NOT rowsecurity").scalars().all()
    for table in open_tables:
        if table == "alembic_version" or table in Base.metadata.tables:
            connection.exec_driver_sql(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY')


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
            elif connection.dialect.name == "postgresql":
                lock_out_public_api(connection)
    engine.dispose()


run_migrations()
