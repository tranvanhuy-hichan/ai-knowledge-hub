from sqlalchemy import func, literal_column, select

from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.ingestion.models.chunk import Chunk


def _hits(kb_ids: list, *extra, document_id=None) -> select:
    """Every search starts here: the permission filter is part of the query itself."""
    statement = (
        select(
            Chunk.id.label("chunk_id"), Chunk.content, Chunk.page_number, Chunk.kb_id,
            Document.id.label("document_id"), Document.name.label("document_name"), *extra,
        )
        .join(Document, Document.id == Chunk.document_id)
        .where(Chunk.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
    )
    if document_id is not None:
        statement = statement.where(Document.id == document_id)
    return statement


class SearchRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def by_meaning(self, kb_ids: list, vector: list[float], model: str, limit: int, document_id=None) -> list:
        distance = Chunk.embedding.cosine_distance(vector)
        statement = (
            _hits(kb_ids, (1 - distance).label("score"), document_id=document_id)
            .where(Chunk.embedding_model == model)
            .order_by(distance).limit(limit)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def by_words(self, kb_ids: list, words: list[str], limit: int, document_id=None) -> list:
        """`words` hold only letters and digits, so they are safe inside a tsquery."""
        config = literal_column("'simple'")
        document = func.to_tsvector(config, Chunk.search_text)
        query = func.to_tsquery(config, " | ".join(words))
        rank = func.ts_rank_cd(document, query)
        statement = (
            _hits(kb_ids, rank.label("score"), document_id=document_id)
            .where(document.op("@@")(query))
            .order_by(rank.desc(), Chunk.id).limit(limit)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def opening(self, kb_ids: list, document_id, limit: int) -> list:
        statement = _hits(kb_ids, document_id=document_id).order_by(Chunk.position).limit(limit)
        async with self._session() as session:
            return list((await session.execute(statement)).all())
