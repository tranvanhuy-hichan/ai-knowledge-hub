import uuid
from datetime import datetime

from knowledgehub.common.schema import CamelModel


class WikiSummaryOut(CamelModel):
    id: uuid.UUID
    title: str
    kind: str
    document_count: int
    updated_at: datetime


class WikiRowOut(WikiSummaryOut):
    description: str


class ExcerptOut(CamelModel):
    page_number: int
    text: str


class SourceOut(CamelModel):
    document_id: uuid.UUID
    heading: str
    summary: str
    excerpts: list[ExcerptOut]


class WikiPageOut(CamelModel):
    id: uuid.UUID
    org_id: uuid.UUID
    title: str
    kind: str
    sources: list[SourceOut]
    related: list[WikiSummaryOut]


class WikiLinkOut(CamelModel):
    source: uuid.UUID
    target: uuid.UUID
    weight: int


class WikiGraphOut(CamelModel):
    nodes: list[WikiSummaryOut]
    links: list[WikiLinkOut]
