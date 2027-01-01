import uuid
from datetime import datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class SummaryOut(CamelModel):
    summary: str
    is_partial: bool


class DocumentIn(CamelModel):
    name: str = Field(max_length=255)
    kb_id: uuid.UUID


class DocumentOut(CamelModel):
    id: uuid.UUID
    kb_id: uuid.UUID
    name: str
    extension: str
    size_bytes: int
    page_count: int
    status: str
    error_message: str
    created_at: datetime
    kb_name: str = ""
    my_role: str = ""
