"""Run the real migrations over a database that already holds data."""

import json

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.config import BACKEND_DIR
from app.db import make_engine


def migrate(url: str, revision: str, down: bool = False) -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("sqlalchemy.url", url)
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    (command.downgrade if down else command.upgrade)(config, revision)


def rows(url: str, query: str):
    engine = make_engine(url)
    with engine.begin() as connection:
        result = connection.execute(text(query))
        found = result.fetchall() if result.returns_rows else []
    engine.dispose()
    return found


INSERT_USER = (
    "INSERT INTO users (id, email, password_hash, name, skin_type, concerns, allergies, timezone, "
    "streak_freeze_balance, created_at) VALUES ({id}, '{id}@x.com', 'h', 'A', {skin}, '[]', '[]', 'UTC', 0, "
    "'2026-01-01')")


def test_skin_type_becomes_a_list_and_back(tmp_path):
    url = f"sqlite:///{(tmp_path / 'old.db').as_posix()}"
    migrate(url, "0001")
    rows(url, INSERT_USER.format(id=1, skin="'oily'"))
    rows(url, INSERT_USER.format(id=2, skin="NULL"))

    migrate(url, "0002")
    assert [json.loads(r[0]) for r in rows(url, "SELECT skin_types FROM users ORDER BY id")] == [["oily"], []]

    migrate(url, "0001", down=True)
    assert [r[0] for r in rows(url, "SELECT skin_type FROM users ORDER BY id")] == ["oily", None]
