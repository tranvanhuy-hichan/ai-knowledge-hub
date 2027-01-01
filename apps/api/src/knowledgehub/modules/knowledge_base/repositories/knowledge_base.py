from sqlalchemy import delete, func, or_, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.common.text import like_pattern
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.ingestion.models.chunk import Chunk
from knowledgehub.modules.knowledge_base.models.knowledge_base import KbMember, KnowledgeBase


def _readable(org_id, user_id, is_admin: bool) -> list:
    conditions = [KnowledgeBase.org_id == org_id, KnowledgeBase.deleted_at.is_(None)]
    if not is_admin:
        shared_with_me = select(KbMember.kb_id).where(KbMember.user_id == user_id)
        conditions.append(or_(KnowledgeBase.visibility == "organization", KnowledgeBase.id.in_(shared_with_me)))
    return conditions


class KnowledgeBaseRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def get(self, kb_id) -> KnowledgeBase | None:
        async with self._session() as session:
            kb = await session.get(KnowledgeBase, kb_id)
            if kb is None or kb.deleted_at is not None:
                return None
            return kb

    async def role_of(self, kb_id, user_id) -> str | None:
        statement = select(KbMember.role).where(KbMember.kb_id == kb_id, KbMember.user_id == user_id)
        async with self._session() as session:
            return await session.scalar(statement)

    async def readable_ids(self, org_id, user_id, is_admin: bool) -> list:
        statement = select(KnowledgeBase.id).where(*_readable(org_id, user_id, is_admin))
        async with self._session() as session:
            return list(await session.scalars(statement))

    async def page(
        self, org_id, user_id, is_admin: bool, keyword: str, shared_only: bool, limit: int, offset: int
    ) -> tuple[list, int]:
        conditions = _readable(org_id, user_id, is_admin)
        if shared_only:
            conditions.append(KnowledgeBase.created_by != user_id)
        if keyword:
            conditions.append(KnowledgeBase.search_name.like(like_pattern(keyword)))
        statement = (
            select(KnowledgeBase, func.count(Document.id))
            .outerjoin(Document, (Document.kb_id == KnowledgeBase.id) & Document.deleted_at.is_(None))
            .where(*conditions)
            .group_by(KnowledgeBase.id)
            .order_by(KnowledgeBase.created_at.desc(), KnowledgeBase.id)
            .limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(KnowledgeBase).where(*conditions)
        async with self._session() as session:
            rows = (await session.execute(statement)).all()
            total = await session.scalar(count)
        items = []
        for kb, document_count in rows:
            kb.document_count = document_count
            items.append(kb)
        return items, total

    async def count_documents(self, kb_id) -> int:
        statement = select(func.count()).select_from(Document).where(
            Document.kb_id == kb_id, Document.deleted_at.is_(None)
        )
        async with self._session() as session:
            return await session.scalar(statement)

    async def insert(self, kb: KnowledgeBase) -> KnowledgeBase:
        async with self._session.begin() as session:
            session.add(kb)
            await session.flush()
            session.add(KbMember(kb_id=kb.id, user_id=kb.created_by, role="manager"))
        return kb

    async def update(self, kb_id, values: dict) -> None:
        async with self._session.begin() as session:
            await session.execute(update(KnowledgeBase).where(KnowledgeBase.id == kb_id).values(**values))

    async def soft_delete(self, kb_id) -> None:
        now = utc_now()
        async with self._session.begin() as session:
            await session.execute(update(KnowledgeBase).where(KnowledgeBase.id == kb_id).values(deleted_at=now))
            await session.execute(delete(Chunk).where(Chunk.kb_id == kb_id))
            await session.execute(
                update(Document).where(Document.kb_id == kb_id, Document.deleted_at.is_(None)).values(deleted_at=now)
            )

    async def members(self, kb_id) -> list:
        statement = (
            select(User.id.label("user_id"), User.email, User.full_name, KbMember.role)
            .join(KbMember, KbMember.user_id == User.id)
            .where(KbMember.kb_id == kb_id)
            .order_by(User.full_name)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def save_member(self, kb_id, user_id, role: str) -> None:
        async with self._session.begin() as session:
            await session.merge(KbMember(kb_id=kb_id, user_id=user_id, role=role))

    async def remove_member(self, kb_id, user_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(KbMember).where(KbMember.kb_id == kb_id, KbMember.user_id == user_id))

    async def grants(self, org_id, user_id) -> list[dict]:
        """Every knowledge base of the organisation with this person's role in it."""
        statement = (
            select(KnowledgeBase.id, KnowledgeBase.name, KnowledgeBase.visibility, KbMember.role)
            .outerjoin(KbMember, (KbMember.kb_id == KnowledgeBase.id) & (KbMember.user_id == user_id))
            .where(KnowledgeBase.org_id == org_id, KnowledgeBase.deleted_at.is_(None))
            .order_by(KnowledgeBase.name)
        )
        async with self._session() as session:
            rows = (await session.execute(statement)).all()
        return [
            {"kb_id": kb_id, "name": name, "visibility": visibility, "role": role or ""}
            for kb_id, name, visibility, role in rows
        ]
