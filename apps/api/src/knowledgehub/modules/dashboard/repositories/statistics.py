"""Counts for the statistics page. Only totals leave this file, never what someone asked."""

from datetime import datetime

from sqlalchemy import extract, func, literal_column, or_, select, union

from knowledgehub.modules.audit.models.audit import AuditLog
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.chat.models.conversation import Citation, Conversation, Message
from knowledgehub.modules.document.models.document import Document
from knowledgehub.modules.knowledge_base.models.knowledge_base import KnowledgeBase
from knowledgehub.modules.task.models.task import Task

# written into the SQL so that SELECT and GROUP BY are the same expression
_ZONE = literal_column("'Asia/Ho_Chi_Minh'")
_UNITS = {name: literal_column(f"'{name}'") for name in ("day", "week", "month")}
_TOP = 8


class StatisticsRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def totals(self, kb_ids: list) -> tuple[int, int]:
        statement = select(func.count(), func.coalesce(func.sum(Document.size_bytes), 0)).where(*_visible(kb_ids))
        async with self._session() as session:
            count, size = (await session.execute(statement)).one()
        return count, size

    async def period(self, org_id, kb_ids: list, start: datetime, end: datetime) -> dict[str, int]:
        documents = select(func.count()).select_from(Document).where(
            *_visible(kb_ids), Document.created_at >= start, Document.created_at < end
        )
        questions = _questions(org_id, start, end).with_only_columns(func.count())
        actions = select(func.count()).select_from(AuditLog).where(*_actions(org_id, kb_ids, start, end))
        people = union(
            select(AuditLog.user_id).where(*_actions(org_id, kb_ids, start, end)),
            _questions(org_id, start, end).with_only_columns(Conversation.user_id),
        ).subquery()
        async with self._session() as session:
            return {
                "documents_added": await session.scalar(documents),
                "questions": await session.scalar(questions),
                "actions": await session.scalar(actions),
                "active_users": await session.scalar(select(func.count()).select_from(people)),
            }

    async def documents_over_time(self, kb_ids: list, start: datetime, unit: str) -> dict:
        bucket = func.date_trunc(_UNITS[unit], func.timezone(_ZONE, Document.created_at))
        statement = (
            select(bucket, func.count()).where(*_visible(kb_ids), Document.created_at >= start).group_by(bucket)
        )
        async with self._session() as session:
            return {moment.date(): count for moment, count in await session.execute(statement)}

    async def questions_over_time(self, org_id, start: datetime, end: datetime, unit: str) -> dict:
        bucket = func.date_trunc(_UNITS[unit], func.timezone(_ZONE, Message.created_at))
        statement = _questions(org_id, start, end).with_only_columns(bucket, func.count()).group_by(bucket)
        async with self._session() as session:
            return {moment.date(): count for moment, count in await session.execute(statement)}

    async def heatmap(self, org_id, kb_ids: list, start: datetime, end: datetime) -> list[dict]:
        events = select(AuditLog.created_at.label("at")).where(*_actions(org_id, kb_ids, start, end)).union_all(
            _questions(org_id, start, end).with_only_columns(Message.created_at.label("at"))
        ).subquery()
        local = func.timezone(_ZONE, events.c.at)
        weekday, hour = extract("isodow", local), extract("hour", local)
        statement = select(weekday, hour, func.count()).group_by(weekday, hour)
        async with self._session() as session:
            rows = await session.execute(statement)
            return [{"weekday": int(day), "hour": int(at), "value": value} for day, at, value in rows]

    async def breakdowns(self, org_id, kb_ids: list, start: datetime, end: datetime) -> dict[str, list]:
        visible = _visible(kb_ids)
        count = func.count().label("value")
        queries = {
            "by_type": select(Document.extension.label("label"), count)
            .where(*visible).group_by(Document.extension).order_by(count.desc()),
            "by_status": select(Document.status.label("label"), count)
            .where(*visible).group_by(Document.status).order_by(count.desc()),
            "by_knowledge_base": select(
                KnowledgeBase.name.label("label"), count, func.sum(Document.size_bytes).label("bytes")
            ).join(Document, Document.kb_id == KnowledgeBase.id)
            .where(*visible).group_by(KnowledgeBase.id, KnowledgeBase.name).order_by(count.desc()).limit(_TOP),
            "by_uploader": select(User.full_name.label("label"), count)
            .join(Document, Document.uploaded_by == User.id)
            .where(*visible).group_by(User.id, User.full_name).order_by(count.desc()).limit(_TOP),
            "by_action": select(AuditLog.action.label("label"), count)
            .where(*_actions(org_id, kb_ids, start, end))
            .group_by(AuditLog.action).order_by(count.desc()).limit(_TOP),
            "by_task_state": select(Task.state.label("label"), count)
            .where(Task.org_id == org_id).group_by(Task.state),
            "top_cited": select(Document.name.label("label"), count, Document.id.label("document_id"))
            .join(Citation, Citation.document_id == Document.id)
            .join(Message, Message.id == Citation.message_id)
            .where(*visible, Message.created_at >= start, Message.created_at < end)
            .group_by(Document.id, Document.name).order_by(count.desc()).limit(_TOP),
        }
        async with self._session() as session:
            return {name: list((await session.execute(query)).all()) for name, query in queries.items()}


def _visible(kb_ids: list) -> tuple:
    return Document.kb_id.in_(kb_ids), Document.deleted_at.is_(None)


def _actions(org_id, kb_ids: list, start: datetime, end: datetime) -> tuple:
    return (
        AuditLog.org_id == org_id,
        or_(AuditLog.kb_id.is_(None), AuditLog.kb_id.in_(kb_ids)),
        AuditLog.created_at >= start,
        AuditLog.created_at < end,
    )


def _questions(org_id, start: datetime, end: datetime):
    return (
        select(Message.id)
        .select_from(Message)
        .join(Conversation, Conversation.id == Message.conversation_id)
        .where(
            Conversation.org_id == org_id, Message.role == "user",
            Message.created_at >= start, Message.created_at < end,
        )
    )
