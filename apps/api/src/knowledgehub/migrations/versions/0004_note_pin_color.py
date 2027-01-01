"""notes can be pinned and coloured"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("notes", sa.Column("is_pinned", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column("notes", sa.Column("color", sa.String(length=16), nullable=False, server_default=""))


def downgrade() -> None:
    op.drop_column("notes", "color")
    op.drop_column("notes", "is_pinned")
