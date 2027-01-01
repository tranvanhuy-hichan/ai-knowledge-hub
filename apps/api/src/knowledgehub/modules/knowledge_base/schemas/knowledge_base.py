import uuid
from datetime import datetime

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class KnowledgeBaseIn(CamelModel):
    name: str = Field(max_length=120)
    description: str = Field("", max_length=500)
    color: str = "green"
    visibility: str = "private"


class KnowledgeBaseOut(CamelModel):
    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    description: str
    color: str
    visibility: str
    created_at: datetime
    document_count: int = 0
    my_role: str = ""
