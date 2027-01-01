import uuid
from datetime import date, datetime

from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from knowledgehub.common.database import Base, Identified, utc_now

TASK_STATES = ("todo", "doing", "review", "done")
PRIORITIES = ("normal", "high", "urgent")


class Task(Identified, Base):
    __tablename__ = "tasks"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    state: Mapped[str] = mapped_column(String(8), default="todo")
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    priority: Mapped[str] = mapped_column(String(8), default="normal", server_default="normal")
    due_date: Mapped[date | None]
    progress: Mapped[int] = mapped_column(default=0, server_default="0")
    updated_at: Mapped[datetime] = mapped_column(default=utc_now)

    __table_args__ = (
        Index("ix_tasks_org_state", "org_id", "state", "created_at"),
        Index("ix_tasks_assignee", "assignee_id", "state"),
    )


class TaskUpdate(Identified, Base):
    """The history of one task: what happened, who did it, what they said."""

    __tablename__ = "task_updates"
    task_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    kind: Mapped[str] = mapped_column(String(16))  # created, moved, progress, comment
    progress: Mapped[int | None]
    content: Mapped[str] = mapped_column(Text, default="")

    __table_args__ = (Index("ix_task_updates_task", "task_id", "created_at"),)


class TaskFile(Identified, Base):
    __tablename__ = "task_files"
    task_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(255))
    size_bytes: Mapped[int]
    storage_key: Mapped[str] = mapped_column(String(100))

    __table_args__ = (Index("ix_task_files_task", "task_id"),)
