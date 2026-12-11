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

    # A user's history must survive: rebuilding `users` on SQLite once cascaded it all away.
    rows(url, "INSERT INTO daily_logs (id, user_id, local_date, updated_at) VALUES (1, 1, '2026-01-01', '2026-01-01')")

    migrate(url, "0002")
    assert rows(url, "SELECT COUNT(*) FROM daily_logs")[0][0] == 1
    assert [json.loads(r[0]) for r in rows(url, "SELECT skin_types FROM users ORDER BY id")] == [["oily"], []]

    migrate(url, "0001", down=True)
    assert rows(url, "SELECT COUNT(*) FROM daily_logs")[0][0] == 1
    assert [r[0] for r in rows(url, "SELECT skin_type FROM users ORDER BY id")] == ["oily", None]


def test_shared_catalog_keeps_private_products_private(tmp_path):
    url = f"sqlite:///{(tmp_path / 'old.db').as_posix()}"
    migrate(url, "0001")
    rows(url, INSERT_USER.format(id=1, skin="NULL"))
    migrate(url, "0002")
    for pid, owner, source, code in ((1, 1, "manual", "NULL"), (2, "NULL", "openbeautyfacts", "'9'")):
        rows(url, "INSERT INTO products (id, name, category, source, external_id, created_by_user_id, created_at) "
                  f"VALUES ({pid}, 'P', 'other', '{source}', {code}, {owner}, '2026-01-01')")
    rows(url, "INSERT INTO user_products (id, user_id, product_id, status, is_patch_test) "
              "VALUES (1, 1, 1, 'active', 0)")

    migrate(url, "0003")
    query = "SELECT contributed_by, shared, verified, times_added FROM products ORDER BY id"
    assert [tuple(r) for r in rows(url, query)] == [(1, 0, 0, 1), (None, 1, 0, 0)]
    assert rows(url, "SELECT COUNT(*) FROM user_products")[0][0] == 1

    migrate(url, "0002", down=True)
    assert [r[0] for r in rows(url, "SELECT created_by_user_id FROM products ORDER BY id")] == [1, None]
    assert rows(url, "SELECT COUNT(*) FROM user_products")[0][0] == 1
