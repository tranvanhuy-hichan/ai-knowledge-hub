from sqlalchemy import func, select, update

from knowledgehub.common.database import utc_now
from knowledgehub.modules.auth.models.user import User
from knowledgehub.modules.notification.models.notification import Notification


class NotificationRepository:
    def __init__(self, session) -> None:
        self._session = session

    async def add_all(self, items: list[Notification]) -> None:
        async with self._session.begin() as session:
            session.add_all(items)

    async def page(self, org_id, user_id, unread_only: bool, limit: int, offset: int) -> tuple[list, int]:
        conditions = [Notification.org_id == org_id, Notification.user_id == user_id]
        if unread_only:
            conditions.append(Notification.read_at.is_(None))
        statement = (
            select(
                Notification.id, Notification.kind, Notification.title, Notification.link,
                Notification.read_at, Notification.created_at, User.full_name.label("actor_name"),
            )
            .join(User, User.id == Notification.actor_id)
            .where(*conditions)
            .order_by(Notification.created_at.desc(), Notification.id)
            .limit(limit).offset(offset)
        )
        count = select(func.count()).select_from(Notification).where(*conditions)
        async with self._session() as session:
            rows = list((await session.execute(statement)).all())
            return rows, await session.scalar(count)

    async def count_unread(self, org_id, user_id) -> int:
        statement = select(func.count()).select_from(Notification).where(
            Notification.org_id == org_id, Notification.user_id == user_id, Notification.read_at.is_(None)
        )
        async with self._session() as session:
            return await session.scalar(statement)

    async def mark_read(self, org_id, user_id, notification_id=None) -> None:
        conditions = [
            Notification.org_id == org_id, Notification.user_id == user_id, Notification.read_at.is_(None)
        ]
        if notification_id is not None:
            conditions.append(Notification.id == notification_id)
        async with self._session.begin() as session:
            await session.execute(update(Notification).where(*conditions).values(read_at=utc_now()))
