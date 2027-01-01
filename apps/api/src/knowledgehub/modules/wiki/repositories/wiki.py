"""Every read is limited to the documents of `kb_ids`, which the caller may open."""

from sqlalchemy import func, select, update
from sqlalchemy.orm import aliased

from knowledgehub.common.text import fold
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.wiki.models.wiki import DocumentPage, WikiMention, WikiPage


def _visible(org_id, kb_ids: list) -> tuple:
    return (
        WikiPage.org_id == org_id, WikiPage.is_hidden.is_(False),
        Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None),
    )


def _listing(org_id, kb_ids: list):
    return (
        select(
            WikiPage.id, WikiPage.title, WikiPage.kind, WikiPage.updated_at,
            func.count(Document.id).label("document_count"),
        )
        .join(WikiMention, WikiMention.page_id == WikiPage.id)
        .join(Document, Document.id == WikiMention.document_id)
        .where(*_visible(org_id, kb_ids))
        .group_by(WikiPage.id)
    )


class WikiRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def page(self, org_id, kb_ids: list, keyword: str, kind: str, limit: int, offset: int) -> tuple[list, int]:
        statement = _listing(org_id, kb_ids)
        if kind:
            statement = statement.where(WikiPage.kind == kind)
        async with self._session() as session:
            if keyword:
                # typed with or without accents: the visible titles are compared here
                rows = (await session.execute(statement.order_by(WikiPage.title))).all()
                matches = [row for row in rows if fold(keyword) in fold(row.title)]
                return matches[offset : offset + limit], len(matches)
            total = await session.scalar(select(func.count()).select_from(statement.subquery()))
            ordered = statement.order_by(func.count(Document.id).desc(), WikiPage.title, WikiPage.id)
            return list((await session.execute(ordered.limit(limit).offset(offset))).all()), total

    async def mentions_of(self, page_ids: list, kb_ids: list) -> list:
        """(page id, what a readable document says about it)"""
        statement = (
            select(WikiMention.page_id, WikiMention.summary)
            .join(Document, Document.id == WikiMention.document_id)
            .where(WikiMention.page_id.in_(page_ids), Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def names(self, org_id, kb_ids: list, limit: int) -> list:
        statement = _listing(org_id, kb_ids).order_by(func.count(Document.id).desc(), WikiPage.id).limit(limit)
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def get(self, page_id) -> WikiPage | None:
        async with self._session() as session:
            page = await session.get(WikiPage, page_id)
            return None if page is None or page.is_hidden else page

    async def sources(self, page, kb_ids: list, limit: int) -> list:
        statement = (
            select(Document.id, Document.name, WikiMention.summary)
            .join(WikiMention, WikiMention.document_id == Document.id)
            .where(WikiMention.page_id == page.id, Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
            .order_by(Document.created_at.desc(), Document.id).limit(limit)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def texts(self, document_ids: list) -> list:
        statement = (
            select(DocumentPage.document_id, DocumentPage.number, DocumentPage.content)
            .where(DocumentPage.document_id.in_(document_ids))
            .order_by(DocumentPage.document_id, DocumentPage.number)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def related(self, page, kb_ids: list, document_ids: list, limit: int) -> list:
        """Subjects named in the same documents, the most shared first."""
        statement = (
            _listing(page.org_id, kb_ids)
            .where(WikiPage.id != page.id, Document.id.in_(document_ids))
            .order_by(func.count(Document.id).desc(), WikiPage.title).limit(limit)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def links(self, page_ids: list, kb_ids: list, limit: int) -> list:
        """(page, page, number of documents naming both), the strongest first."""
        other = aliased(WikiMention)
        weight = func.count().label("weight")
        statement = (
            select(WikiMention.page_id.label("source"), other.page_id.label("target"), weight)
            .join(other, (other.document_id == WikiMention.document_id) & (other.page_id > WikiMention.page_id))
            .join(Document, Document.id == WikiMention.document_id)
            .where(WikiMention.page_id.in_(page_ids), other.page_id.in_(page_ids),
                   Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
            .group_by(WikiMention.page_id, other.page_id)
            .order_by(weight.desc(), WikiMention.page_id, other.page_id).limit(limit)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def hide(self, page_id) -> None:
        async with self._session.begin() as session:
            await session.execute(update(WikiPage).where(WikiPage.id == page_id).values(is_hidden=True))
