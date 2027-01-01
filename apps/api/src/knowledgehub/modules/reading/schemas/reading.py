import uuid
from datetime import date, datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class ReadRequestIn(CamelModel):
    user_ids: list[uuid.UUID] = Field(default_factory=list, max_length=2000)
    due_date: date | None = None


class PersonOut(CamelModel):
    user_id: uuid.UUID
    full_name: str


class RecipientOut(PersonOut):
    read_at: datetime | None


class ReadStateOut(CamelModel):
    can_manage: bool
    is_requested: bool
    due_date: date | None
    is_mine: bool
    my_read_at: datetime | None
    total: int
    read_count: int
    recipients: list[RecipientOut]
    candidates: list[PersonOut]


class ReadingOut(CamelModel):
    """One line of the list; the last fields depend on whether it was asked of me or by me."""

    document_id: uuid.UUID
    name: str
    due_date: date | None
    created_at: datetime
    read_at: datetime | None = None
    requested_by: str = ""
    total: int = 0
    read_count: int = 0
