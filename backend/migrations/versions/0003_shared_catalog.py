"""shared product catalog and ingredient suggestions

Products become shareable. Rows that were private before stay private.

Revision ID: 0003
Revises: 0002
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    with op.batch_alter_table("products") as batch:
        batch.add_column(sa.Column("contributed_by", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("shared", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch.add_column(sa.Column("verified", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch.add_column(sa.Column("country", sa.String(length=2), nullable=True))
        batch.add_column(sa.Column("barcode", sa.String(length=14), nullable=True))
        batch.add_column(sa.Column("times_added", sa.Integer(), nullable=False, server_default="0"))

    op.execute("UPDATE products SET contributed_by = created_by_user_id, shared = (created_by_user_id IS NULL)")
    op.execute("UPDATE products SET times_added = "
               "(SELECT COUNT(*) FROM user_products u WHERE u.product_id = products.id)")

    with op.batch_alter_table("products") as batch:
        batch.drop_index("ix_products_created_by_user_id")
        batch.drop_constraint("fk_products_created_by_user_id_users", type_="foreignkey")
        batch.drop_column("created_by_user_id")
        # SET NULL, not CASCADE: a shared product outlives the account that added it.
        batch.create_foreign_key("fk_products_contributed_by_users", "users", ["contributed_by"], ["id"],
                                 ondelete="SET NULL")
        batch.create_index("ix_products_contributed_by", ["contributed_by"])
        batch.create_index("ix_products_barcode", ["barcode"])

    op.create_table(
        "product_suggestions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("product_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("ingredients_text", sa.Text(), nullable=False),
        sa.Column("note", sa.String(length=300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE",
                                name="fk_product_suggestions_product_id_products"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE",
                                name="fk_product_suggestions_user_id_users"),
        sa.PrimaryKeyConstraint("id", name="pk_product_suggestions"),
    )
    op.create_index("ix_product_suggestions_product_id", "product_suggestions", ["product_id"])
    op.create_index("ix_product_suggestions_user_id", "product_suggestions", ["user_id"])


def downgrade() -> None:
    op.drop_table("product_suggestions")
    with op.batch_alter_table("products") as batch:
        batch.add_column(sa.Column("created_by_user_id", sa.Integer(), nullable=True))
    op.execute("UPDATE products SET created_by_user_id = CASE WHEN shared THEN NULL ELSE contributed_by END")
    with op.batch_alter_table("products") as batch:
        batch.drop_index("ix_products_barcode")
        batch.drop_index("ix_products_contributed_by")
        batch.drop_constraint("fk_products_contributed_by_users", type_="foreignkey")
        for column in ("contributed_by", "shared", "verified", "country", "barcode", "times_added"):
            batch.drop_column(column)
        batch.create_foreign_key("fk_products_created_by_user_id_users", "users", ["created_by_user_id"], ["id"],
                                 ondelete="CASCADE")
        batch.create_index("ix_products_created_by_user_id", ["created_by_user_id"])
