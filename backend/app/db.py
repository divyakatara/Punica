"""SQLAlchemy engine and session. DATABASE_URL picks SQLite (local) or PostgreSQL (deployed)."""

from collections.abc import Iterator

from sqlalchemy import Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def normalize_url(url: str) -> str:
    """Hosts hand out "postgres://" or "postgresql://"; both mean the psycopg 3 driver here."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def make_engine(url: str, *, foreign_keys: bool = True, **kwargs) -> Engine:
    url = normalize_url(url)
    postgres = url.startswith("postgresql")
    if url.startswith("sqlite"):
        kwargs.setdefault("connect_args", {"check_same_thread": False})
    elif postgres:
        # Hosted poolers drop idle connections and allow only a few. Unprepared statements also
        # work through a transaction-mode pooler.
        kwargs.setdefault("connect_args", {"prepare_threshold": None})
        if "poolclass" not in kwargs:
            kwargs.setdefault("pool_pre_ping", True)
            kwargs.setdefault("pool_size", 3)
            kwargs.setdefault("max_overflow", 5)
    engine = create_engine(url, **kwargs)
    if postgres:
        # Timestamps are compared as UTC throughout.
        @event.listens_for(engine, "connect")
        def _use_utc(connection, _record):
            with connection.cursor() as cursor:
                cursor.execute("SET TIME ZONE 'UTC'")
            connection.commit()

    if url.startswith("sqlite") and foreign_keys:
        # SQLite ignores foreign keys unless asked.
        @event.listens_for(engine, "connect")
        def _enable_foreign_keys(connection, _record):
            connection.execute("PRAGMA foreign_keys=ON")

    return engine


engine = make_engine(get_settings().database_url)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
