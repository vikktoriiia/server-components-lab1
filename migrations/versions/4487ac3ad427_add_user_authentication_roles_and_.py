"""Add user authentication roles and category ownership.

Revision ID: 4487ac3ad427
Revises: 45c296b6f7c5
Create Date: 2026-12-15 15:39:38.698940
"""

import sqlalchemy as sa
from alembic import op

revision = "4487ac3ad427"
down_revision = "45c296b6f7c5"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(
            sa.Column("username", sa.String(100), nullable=True)
        )
        batch_op.add_column(
            sa.Column("password_hash", sa.String(255), nullable=True)
        )
        batch_op.add_column(
            sa.Column(
                "role",
                sa.String(20),
                server_default="user",
                nullable=False,
            )
        )

    op.execute(
        "UPDATE users SET username = 'legacy_' || id::text "
        "WHERE username IS NULL"
    )

    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column(
            "username",
            existing_type=sa.String(100),
            nullable=False,
        )
        batch_op.create_unique_constraint(
            "uq_users_username",
            ["username"],
        )
        batch_op.create_check_constraint(
            "ck_user_role_valid",
            "role IN ('user', 'auditor', 'admin')",
        )

    with op.batch_alter_table("categories") as batch_op:
        batch_op.add_column(
            sa.Column("owner_id", sa.Integer(), nullable=True)
        )
        batch_op.create_index(
            "ix_categories_owner_id",
            ["owner_id"],
            unique=False,
        )
        batch_op.create_foreign_key(
            "fk_categories_owner_id_users",
            "users",
            ["owner_id"],
            ["id"],
            ondelete="CASCADE",
        )


def downgrade():
    with op.batch_alter_table("categories") as batch_op:
        batch_op.drop_constraint(
            "fk_categories_owner_id_users",
            type_="foreignkey",
        )
        batch_op.drop_index("ix_categories_owner_id")
        batch_op.drop_column("owner_id")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_constraint(
            "ck_user_role_valid",
            type_="check",
        )
        batch_op.drop_constraint(
            "uq_users_username",
            type_="unique",
        )
        batch_op.drop_column("role")
        batch_op.drop_column("password_hash")
        batch_op.drop_column("username")