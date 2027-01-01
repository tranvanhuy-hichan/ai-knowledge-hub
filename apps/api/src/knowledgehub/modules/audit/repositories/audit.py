import uuid
from dataclasses import dataclass

from sqlalchemy import and_, func, or_, select

from knowledgehub.modules.audit.models.audit import AuditLog
from knowledgehub.modules.auth.models.user import User


@dataclass
class Scope:
    """What one reader of the log may see."""

    user_id: uuid.UUID
    is_admin: bool
    kb_ids: list


class AuditRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def add(self, org_id, user_id, action: str, kb_id=None, target_name: str = "") -> None:
        async with self._session.begin() as session:
            session.add(AuditLog(org_id=org_id, user_id=user_id, action=action, kb_id=kb_id, target_name=target_name))

    async def page(self, org_id, scope: Scope, filters: dict, limit: int, offset: int) -> tuple[list, int]:
        conditions = _visible(org_id, scope) + _filtered(filters)
        count = select(func.count()).select_from(AuditLog).where(*conditions)
        async with self._session() as session:
            total = await session.scalar(count)
        return await self.recent(org_id, scope, limit, offset, filters), total

    async def recent(self, org_id, scope: Scope, limit: int, offset: int = 0, filters: dict | None = None) -> list:
        statement = (
            select(
                AuditLog.id, AuditLog.user_id, AuditLog.action, AuditLog.target_name, AuditLog.created_at,
                User.full_name.label("user_name"),
            )
            .join(User, User.id == AuditLog.user_id)
            .where(*_visible(org_id, scope), *_filtered(filters or {}))
            .order_by(AuditLog.created_at.desc(), AuditLog.id)
            .limit(limit).offset(offset)
        )
        async with self._session() as session:
            return list((await session.execute(statement)).all())


def _visible(org_id, scope: Scope) -> list:
    """Entries outside a knowledge base (members, tasks) are for administrators and their author."""
    outside_kb = AuditLog.kb_id.is_(None)
    if not scope.is_admin:
        outside_kb = and_(outside_kb, AuditLog.user_id == scope.user_id)
    return [AuditLog.org_id == org_id, or_(outside_kb, AuditLog.kb_id.in_(scope.kb_ids))]


def _filtered(filters: dict) -> list:
    conditions = []
    if filters.get("kind"):
        conditions.append(AuditLog.action.startswith(f"{filters['kind']}.", autoescape=True))
    if filters.get("user_id"):
        conditions.append(AuditLog.user_id == filters["user_id"])
    return conditions
