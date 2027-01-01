import uuid

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class SearchIn(CamelModel):
    query: str = Field(max_length=1000)
    kb_ids: list[uuid.UUID] = []
    limit: int = 10


class HitOut(CamelModel):
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_name: str
    page_number: int
    content: str
