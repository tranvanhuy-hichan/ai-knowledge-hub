import uuid
from datetime import datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class NoteIn(CamelModel):
    title: str = Field(max_length=200)
    content: str = Field("", max_length=100_000)
    is_pinned: bool = False
    color: str = Field("", max_length=16)


class NoteOut(CamelModel):
    id: uuid.UUID
    title: str
    content: str
    is_pinned: bool
    color: str
    updated_at: datetime
