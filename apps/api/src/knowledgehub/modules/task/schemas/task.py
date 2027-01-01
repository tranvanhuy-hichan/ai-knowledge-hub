import uuid
from datetime import date, datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class TaskIn(CamelModel):
    name: str = Field(max_length=200)
    description: str = Field("", max_length=10_000)
    assignee_id: uuid.UUID | None = None
    priority: str = "normal"
    due_date: date | None = None


class MoveIn(CamelModel):
    state: str
    note: str = Field("", max_length=10_000)


class ProgressIn(CamelModel):
    progress: int
    note: str = Field(max_length=10_000)


class CommentIn(CamelModel):
    content: str = Field(max_length=10_000)


class TaskOut(CamelModel):
    id: uuid.UUID
    name: str
    description: str
    state: str
    priority: str
    due_date: date | None
    progress: int
    assignee_id: uuid.UUID | None
    assignee_name: str
    creator_name: str
    can_edit: bool
    moves: list[str]
    note_prompts: dict[str, str]
    created_at: datetime
    updated_at: datetime


class TaskUpdateOut(CamelModel):
    id: uuid.UUID
    kind: str
    progress: int | None
    content: str
    user_name: str
    created_at: datetime


class TaskFileOut(CamelModel):
    id: uuid.UUID
    name: str
    size_bytes: int


class TaskDetailOut(TaskOut):
    history: list[TaskUpdateOut]
    files: list[TaskFileOut]
