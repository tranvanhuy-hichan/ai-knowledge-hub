"""task workflow, account passwords, notifications"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def _identity() -> list:
    return [
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.add_column("users", sa.Column("password_hash", sa.String(200), nullable=True))

    op.add_column("tasks", sa.Column("assignee_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=True))
    op.add_column("tasks", sa.Column("priority", sa.String(8), nullable=False, server_default="normal"))
    op.add_column("tasks", sa.Column("due_date", sa.Date(), nullable=True))
    op.add_column("tasks", sa.Column("progress", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("tasks", sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True))
    op.alter_column("tasks", "description", type_=sa.Text())
    op.execute("UPDATE tasks SET assignee_id = created_by, updated_at = created_at")
    op.execute("UPDATE tasks SET progress = 100 WHERE state = 'done'")
    op.alter_column("tasks", "updated_at", nullable=False)
    op.create_index("ix_tasks_assignee", "tasks", ["assignee_id", "state"])

    op.create_table(
        "task_updates",
        sa.Column("task_id", sa.Uuid(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("progress", sa.Integer(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        *_identity(),
    )
    op.create_index("ix_task_updates_task", "task_updates", ["task_id", "created_at"])

    op.create_table(
        "task_files",
        sa.Column("task_id", sa.Uuid(), sa.ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("storage_key", sa.String(100), nullable=False),
        *_identity(),
    )
    op.create_index("ix_task_files_task", "task_files", ["task_id"])

    op.create_table(
        "notifications",
        sa.Column("org_id", sa.Uuid(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("actor_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", sa.String(16), nullable=False),
        sa.Column("title", sa.String(400), nullable=False),
        sa.Column("link", sa.String(200), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        *_identity(),
    )
    op.create_index("ix_notifications_user", "notifications", ["user_id", "org_id", "created_at"])


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("task_files")
    op.drop_table("task_updates")
    op.drop_index("ix_tasks_assignee", "tasks")
    for column in ("updated_at", "progress", "due_date", "priority", "assignee_id"):
        op.drop_column("tasks", column)
    op.drop_column("users", "password_hash")
