from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert

from knowledgehub.common.database import utc_now
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.knowledge_base.models.knowledge_base import KnowledgeBase
from knowledgehub.modules.wiki.models.wiki import DocumentPage, WikiMention, WikiPage


class WikiBuildRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def next_document(self):
        statement = (
            select(
                Document.id, Document.storage_key, Document.extension, KnowledgeBase.org_id,
            )
            .join(KnowledgeBase, KnowledgeBase.id == Document.kb_id)
            .where(Document.status == "ready", Document.deleted_at.is_(None), Document.wiki_built_at.is_(None))
            .order_by(Document.created_at).limit(1)
        )
        async with self._session() as session:
            return (await session.execute(statement)).first()

    async def mark_built(self, document_id) -> None:
        async with self._session.begin() as session:
            await session.execute(
                update(Document).where(Document.id == document_id)
                .values(wiki_built_at=utc_now(), updated_at=Document.updated_at)
            )

    async def save_text(self, document_id, pages: list[str]) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(DocumentPage).where(DocumentPage.document_id == document_id))
            session.add_all(
                DocumentPage(document_id=document_id, number=number, content=content)
                for number, content in enumerate(pages, start=1)
            )

    async def add_pages(self, org_id, found: list) -> list:
        """Only the subjects that had no page yet are returned."""
        if not found:
            return []
        rows = [{"org_id": org_id, "title": item.title, "key": item.key, "kind": item.kind} for item in found]
        statement = (
            insert(WikiPage).values(rows).on_conflict_do_nothing(constraint="uq_wiki_pages_org_key")
            .returning(WikiPage.id, WikiPage.title)
        )
        async with self._session.begin() as session:
            return list((await session.execute(statement)).all())

    async def pages_of(self, org_id) -> list:
        statement = select(WikiPage.id, WikiPage.title, WikiPage.key).where(WikiPage.org_id == org_id)
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def documents_containing(self, org_id, word: str) -> list:
        """(document id, its text) for the documents that hold the word somewhere."""
        statement = (
            select(DocumentPage.document_id, DocumentPage.content)
            .join(Document, Document.id == DocumentPage.document_id)
            .join(KnowledgeBase, KnowledgeBase.id == Document.kb_id)
            .where(KnowledgeBase.org_id == org_id, DocumentPage.content.icontains(word, autoescape=True))
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def replace_mentions(self, document_id, summaries: dict) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(WikiMention).where(WikiMention.document_id == document_id))
            session.add_all(
                WikiMention(page_id=page_id, document_id=document_id, summary=summary)
                for page_id, summary in summaries.items()
            )
            if summaries:
                await session.execute(update(WikiPage).where(WikiPage.id.in_(summaries)).values(updated_at=utc_now()))

    async def add_mentions(self, page_id, document_ids: list) -> None:
        if not document_ids:
            return
        rows = [{"page_id": page_id, "document_id": item, "summary": ""} for item in set(document_ids)]
        async with self._session.begin() as session:
            await session.execute(insert(WikiMention).values(rows).on_conflict_do_nothing())
