from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.modules.notification.models.notification import Notification
from knowledgehub.modules.notification.repositories.notification import NotificationRepository


class NotificationService:
    """Every query is limited to the person asking, so a foreign id changes nothing."""

    def __init__(self, repository: NotificationRepository) -> None:
        self._repository = repository

    async def send(self, org_id, actor_id, recipients: set, kind: str, title: str, link: str) -> None:
        items = [
            Notification(org_id=org_id, user_id=user_id, actor_id=actor_id, kind=kind, title=title[:400], link=link)
            for user_id in recipients
            if user_id is not None and user_id != actor_id
        ]
        if items:
            await self._repository.add_all(items)

    async def list_page(self, org_id, user_id, unread_only: bool, pagination: Pagination) -> Page:
        items, total = await self._repository.page(
            org_id, user_id, unread_only, pagination.page_size, pagination.offset
        )
        return make_page(items, total, pagination)

    async def count_unread(self, org_id, user_id) -> int:
        return await self._repository.count_unread(org_id, user_id)

    async def mark_read(self, org_id, user_id, notification_id=None) -> None:
        await self._repository.mark_read(org_id, user_id, notification_id)
