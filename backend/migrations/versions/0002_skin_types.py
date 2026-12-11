"""skin_type (one value) becomes skin_types (a list)

Revision ID: 0002
Revises: 0001
"""

import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("skin_types", sa.JSON(), nullable=False, server_default="[]"))
    bind = op.get_bind()
    for user_id, skin_type in bind.execute(sa.text("SELECT id, skin_type FROM users WHERE skin_type IS NOT NULL")):
        bind.execute(sa.text("UPDATE users SET skin_types = :value WHERE id = :id"),
                     {"value": json.dumps([skin_type]), "id": user_id})
    with op.batch_alter_table("users") as batch:
        batch.drop_column("skin_type")


def downgrade() -> None:
    op.add_column("users", sa.Column("skin_type", sa.String(length=20), nullable=True))
    bind = op.get_bind()
    for user_id, skin_types in bind.execute(sa.text("SELECT id, skin_types FROM users")):
        values = json.loads(skin_types) if isinstance(skin_types, str) else skin_types
        if values:
            bind.execute(sa.text("UPDATE users SET skin_type = :value WHERE id = :id"),
                         {"value": values[0], "id": user_id})
    with op.batch_alter_table("users") as batch:
        batch.drop_column("skin_types")
