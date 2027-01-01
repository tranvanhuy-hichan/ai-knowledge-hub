from sqlalchemy import delete, exists, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert

from knowledgehub.common.database import utc_now
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.knowledge_base.models.knowledge_base import KbMember, KnowledgeBase
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES, OrgMember
from knowledgehub.modules.reading.models.reading import ReadReceipt, ReadRequest

_TOTAL = func.count(ReadReceipt.user_id)
_READ = func.count(ReadReceipt.read_at)


class ReadingRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def readers(self, org_id, kb_id) -> list:
        """(user id, full name) of everyone who may open the documents of a knowledge base."""
        open_to_all = exists().where(KnowledgeBase.id == kb_id, KnowledgeBase.visibility == "organization")
        invited = exists().where(KbMember.kb_id == kb_id, KbMember.user_id == OrgMember.user_id)
        statement = (
            select(User.id, User.full_name)
            .join(OrgMember, OrgMember.user_id == User.id)
            .where(OrgMember.org_id == org_id, or_(OrgMember.role.in_(ADMIN_ROLES), open_to_all, invited))
            .order_by(User.full_name, User.id)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def find(self, document_id) -> ReadRequest | None:
        async with self._session() as session:
            return await session.scalar(select(ReadRequest).where(ReadRequest.document_id == document_id))

    async def save(self, document_id, requested_by, due_date, user_ids: list) -> None:
        """Asking again adds people and moves the date; what was read stays read."""
        async with self._session.begin() as session:
            request = await session.scalar(select(ReadRequest).where(ReadRequest.document_id == document_id))
            if request is None:
                request = ReadRequest(document_id=document_id, requested_by=requested_by, due_date=due_date)
                session.add(request)
                await session.flush()
            else:
                request.due_date = due_date
            rows = [{"request_id": request.id, "user_id": user_id} for user_id in user_ids]
            await session.execute(insert(ReadReceipt).values(rows).on_conflict_do_nothing())

    async def recipients(self, request_id) -> list:
        statement = (
            select(ReadReceipt.user_id, User.full_name, ReadReceipt.read_at)
            .join(User, User.id == ReadReceipt.user_id)
            .where(ReadReceipt.request_id == request_id)
            .order_by(ReadReceipt.read_at.is_not(None), User.full_name)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())

    async def confirm(self, request_id, user_id) -> None:
        async with self._session.begin() as session:
            await session.execute(
                update(ReadReceipt)
                .where(ReadReceipt.request_id == request_id, ReadReceipt.user_id == user_id,
                       ReadReceipt.read_at.is_(None))
                .values(read_at=utc_now())
            )

    async def remove(self, request_id) -> None:
        async with self._session.begin() as session:
            await session.execute(delete(ReadRequest).where(ReadRequest.id == request_id))

    async def to_read(self, user_id, kb_ids: list, limit: int, offset: int) -> tuple[list, int]:
        """What was asked of this person, the unread first."""
        conditions = (ReadReceipt.user_id == user_id, Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
        statement = (
            select(
                Document.id.label("document_id"), Document.name, ReadRequest.due_date, ReadRequest.created_at,
                ReadReceipt.read_at, User.full_name.label("requested_by"),
            )
            .join(ReadRequest, ReadRequest.document_id == Document.id)
            .join(ReadReceipt, ReadReceipt.request_id == ReadRequest.id)
            .join(User, User.id == ReadRequest.requested_by)
            .where(*conditions)
            .order_by(ReadReceipt.read_at.is_not(None), ReadRequest.created_at.desc(), Document.id)
            .limit(limit).offset(offset)
        )
        count = (
            select(func.count()).select_from(ReadReceipt)
            .join(ReadRequest, ReadRequest.id == ReadReceipt.request_id)
            .join(Document, Document.id == ReadRequest.document_id)
            .where(*conditions)
        )
        async with self._session() as session:
            rows = list((await session.execute(statement)).all())
            return rows, await session.scalar(count)

    async def unread_count(self, user_id, kb_ids: list) -> int:
        statement = (
            select(func.count()).select_from(ReadReceipt)
            .join(ReadRequest, ReadRequest.id == ReadReceipt.request_id)
            .join(Document, Document.id == ReadRequest.document_id)
            .where(
                ReadReceipt.user_id == user_id, ReadReceipt.read_at.is_(None),
                Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None),
            )
        )
        async with self._session() as session:
            return await session.scalar(statement)

    async def sent(self, user_id, kb_ids: list, limit: int, offset: int) -> tuple[list, int]:
        conditions = (ReadRequest.requested_by == user_id, Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None))
        statement = (
            select(
                Document.id.label("document_id"), Document.name, ReadRequest.due_date, ReadRequest.created_at,
                _TOTAL.label("total"), _READ.label("read_count"),
            )
            .join(ReadRequest, ReadRequest.document_id == Document.id)
            .join(ReadReceipt, ReadReceipt.request_id == ReadRequest.id)
            .where(*conditions)
            .group_by(Document.id, ReadRequest.id)
            .order_by(ReadRequest.created_at.desc(), Document.id)
            .limit(limit).offset(offset)
        )
        count = (
            select(func.count()).select_from(ReadRequest)
            .join(Document, Document.id == ReadRequest.document_id)
            .where(*conditions)
        )
        async with self._session() as session:
            rows = list((await session.execute(statement)).all())
            return rows, await session.scalar(count)
