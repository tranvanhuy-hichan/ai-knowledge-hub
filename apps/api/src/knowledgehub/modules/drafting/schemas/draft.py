import uuid
from datetime import datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class DraftCreateIn(CamelModel):
    title: str = Field(max_length=200)
    kind: str = Field(max_length=40)
    content: str = Field("", max_length=500_000)


class DraftUpdateIn(CamelModel):
    title: str = Field(max_length=200)
    content: str = Field("", max_length=500_000)


class DraftSummaryOut(CamelModel):
    id: uuid.UUID
    title: str
    kind: str
    created_at: datetime
    updated_at: datetime


class DraftOut(DraftSummaryOut):
    content: str
