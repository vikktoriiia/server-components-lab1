"""Seed default UAH currency

Revision ID: 45c296b6f7c5
Revises: f604e231a820
Create Date: 2026-12-15 12:43:53.812729

"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "45c296b6f7c5"
down_revision = "f604e231a820"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("INSERT INTO currencies (code, rate) VALUES ('UAH', 1.00000000)")


def downgrade():
    op.execute("DELETE FROM currencies WHERE code = 'UAH'")
