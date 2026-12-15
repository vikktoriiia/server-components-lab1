"""Seed default UAH currency.

Revision ID: a5b000000001
Revises: dc2928ca1818
"""

import sqlalchemy as sa
from alembic import op

revision = "a5b000000001"
down_revision = "dc2928ca1818"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        sa.text(
            """
            INSERT INTO currencies (code, rate)
            VALUES ('UAH', 1.00000000)
            """
        )
    )


def downgrade():
    op.execute(
        sa.text(
            """
            DELETE FROM currencies
            WHERE code = 'UAH'
            """
        )
    )
