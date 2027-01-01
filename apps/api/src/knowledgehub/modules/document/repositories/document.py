from datetime import datetime

from sqlalchemy import delete, func, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.common.text import like_pattern
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.ingestion.models.chunk import Chunk, IngestionJob
from knowledgehub.modules.knowledge_base.models.knowledge_base import KnowledgeBase

_ORDERS = {
    "newest": Document.created_at.desc(),
    "oldest": Document.created_at.asc(),
    "name": Document.search_name.asc(),
    "size": Document.size_bytes.desc(),
}


class DocumentRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, document_id) -> Document | None:
        async with self._session() as session:
            document = await session.get(Document, document_id)
            if document is None or document.deleted_at is not None:
                return None
            return document

    async def find_duplicate(self, kb_id, checksum: str) -> Document | None:
        statement = select(Document).where(
            Document.kb_id == kb_id, Document.checksum == checksum, Document.deleted_at.is_(None)
        )
        async with self._session() as session:
            return await session.scalar(statement)

    async def page(
        self, kb_ids: list, keyword: str, extension: str, status: str, limit: int, offset: int, sort: str = "newest"
    ) -> tuple[list, int]:
        conditions = [Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None)]
        if keyword:
            conditions.append(Document.search_name.like(like_pattern(keyword)))
        if extension:
            conditions.append(Document.extension == extension)
        if status:
            conditions.append(Document.status == status)
        statement = (
            select(Document, KnowledgeBase.name)
            .join(KnowledgeBase, KnowledgeBase.id == Document.kb_id)
            .where(*conditions)
            .order_by(_ORDERS.get(sort, _ORDERS["newest"]), Document.id)
            .limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Document).where(*conditions)
        async with self._session() as session:
            rows = (await session.execute(statement)).all()
            total = await session.scalar(count)
        items = []
        for document, kb_name in rows:
            document.kb_name = kb_name
            items.append(document)
        return items, total

    async def passages(self, document_id) -> list[str]:
        statement = select(Chunk.content).where(Chunk.document_id == document_id).order_by(Chunk.position)
        async with self._session() as session:
            return list(await session.scalars(statement))

    async def insert_with_job(self, document: Document) -> Document:
        async with self._session.begin() as session:
            session.add(document)
            await session.flush()
            session.add(IngestionJob(document_id=document.id))
        return document

    async def rename_and_move(self, document_id, name: str, search_name: str, kb_id) -> None:
        """The chunks carry the knowledge base too: both change together or not at all."""
        values = {"name": name, "search_name": search_name, "kb_id": kb_id, "updated_at": utc_now()}
        async with self._session.begin() as session:
            await session.execute(update(Document).where(Document.id == document_id).values(**values))
            await session.execute(update(Chunk).where(Chunk.document_id == document_id).values(kb_id=kb_id))

    async def soft_delete(self, document_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Chunk).where(Chunk.document_id == document_id))
            await session.execute(update(Document).where(Document.id == document_id).values(deleted_at=utc_now()))

    async def requeue(self, document_id) -> None:
        async with self._session.begin() as session:
            await session.execute(
                update(Document).where(Document.id == document_id).values(status="queued", error_message="")
            )
            session.add(IngestionJob(document_id=document_id))

    async def deleted_before(self, moment: datetime, limit: int) -> list[Document]:
        statement = select(Document).where(Document.deleted_at < moment).limit(limit)
        async with self._session() as session:
            return list(await session.scalars(statement))

    async def purge(self, document_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(Document).where(Document.id == document_id))
