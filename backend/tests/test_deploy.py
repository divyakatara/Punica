"""Things that only matter once deployed: database URLs, allowed origins, and PostgreSQL itself."""

import json
import os

import pytest
from sqlalchemy import text

from app.config import Settings
from app.db import Base, make_engine, normalize_url
from tests.test_migrations import INSERT_USER, migrate, rows


def test_postgres_urls_use_the_installed_driver():
    for given in ("postgres://u:p@h:5432/d", "postgresql://u:p@h:5432/d"):
        assert normalize_url(given) == "postgresql+psycopg://u:p@h:5432/d"
    assert normalize_url("sqlite:///./punica.db") == "sqlite:///./punica.db"


def test_allowed_origins_is_a_forgiving_list(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://punica.vercel.app/, http://localhost:5173 ,")
    assert Settings().cors_origins == ["https://punica.vercel.app", "http://localhost:5173"]


def test_cors_allows_only_listed_origins(client):
    ours = client.get("/health", headers={"Origin": "http://localhost:5173"})
    theirs = client.get("/health", headers={"Origin": "https://evil.example"})
    assert ours.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in theirs.headers


@pytest.fixture
def postgres_url():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set TEST_DATABASE_URL to a throwaway PostgreSQL database")
    engine = make_engine(url)
    with engine.begin() as connection:
        Base.metadata.drop_all(connection)
        connection.execute(text("DROP TABLE IF EXISTS alembic_version"))
    engine.dispose()
    return url


def test_migrations_keep_data_and_lock_the_public_api_on_postgres(postgres_url):
    migrate(postgres_url, "0001")
    rows(postgres_url, INSERT_USER.format(id=1, skin="'oily'"))
    rows(postgres_url, "INSERT INTO daily_logs (id, user_id, local_date, updated_at) "
                       "VALUES (1, 1, '2026-01-01', '2026-01-01')")

    migrate(postgres_url, "head")
    assert rows(postgres_url, "SELECT COUNT(*) FROM daily_logs")[0][0] == 1
    stored = rows(postgres_url, "SELECT skin_types FROM users")[0][0]
    assert (json.loads(stored) if isinstance(stored, str) else stored) == ["oily"]

    unprotected = rows(postgres_url, "SELECT tablename FROM pg_tables "
                                     "WHERE schemaname = current_schema() AND NOT rowsecurity")
    assert unprotected == []

    migrate(postgres_url, "0001", down=True)
    assert rows(postgres_url, "SELECT skin_type FROM users")[0][0] == "oily"
    migrate(postgres_url, "head")
