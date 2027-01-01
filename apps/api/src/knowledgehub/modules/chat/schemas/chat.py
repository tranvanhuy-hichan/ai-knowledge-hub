import uuid
from datetime import datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class ConversationIn(CamelModel):
    title: str = Field(max_length=200)
    kb_ids: list[uuid.UUID] = []


class QuestionIn(CamelModel):
    content: str = Field(max_length=2000)
    document_id: uuid.UUID | None = None


class ConversationOut(CamelModel):
    id: uuid.UUID
    title: str
    kb_ids: list[uuid.UUID]
    updated_at: datetime


class CitationOut(CamelModel):
    marker: int
    document_id: uuid.UUID
    document_name: str
    page_number: int
    quote: str


class MessageOut(CamelModel):
    id: uuid.UUID
    role: str
    content: str
    created_at: datetime
    is_hidden: bool = False
    citations: list[CitationOut] = []
