import uuid

from pydantic import Field

from knowledgehub.common.schema import CamelModel


class DraftIn(CamelModel):
    kind: str = Field(max_length=40)
    request: str = Field(max_length=2000)


class RewriteIn(CamelModel):
    action: str = Field(max_length=20)
    text: str = Field(max_length=4000)


class WordIn(CamelModel):
    content: str = Field(max_length=500_000)


class CompareIn(CamelModel):
    first_id: uuid.UUID
    second_id: uuid.UUID


class CompareOut(CamelModel):
    analysis: str
    is_partial: bool
    only_first: list[str]
    only_second: list[str]
