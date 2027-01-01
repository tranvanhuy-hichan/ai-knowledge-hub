from datetime import date

from knowledgehub.common.errors import Invalid, NotFound, PermissionDenied
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.document.services.document import DocumentService
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.notification.services.notification import NotificationService
from knowledgehub.modules.reading.repositories.reading import ReadingRepository

_MANAGING_ROLES = ("editor", "manager")


class ReadingService:
    def __init__(
        self,
        repository: ReadingRepository,
        documents: DocumentService,
        access: AccessService,
        notifications: NotificationService,
        audit: AuditRepository,
    ) -> None:
        self._repository = repository
        self._documents = documents
        self._access = access
        self._notifications = notifications
        self._audit = audit

    async def list_page(self, org_id, user_id, scope: str, pagination: Pagination) -> Page:
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        find = self._repository.sent if scope == "sent" else self._repository.to_read
        items, total = await find(user_id, kb_ids, pagination.page_size, pagination.offset)
        return make_page(items, total, pagination)

    async def unread_count(self, org_id, user_id) -> int:
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        return await self._repository.unread_count(user_id, kb_ids)

    async def get(self, document_id, user_id) -> dict:
        document = await self._documents.get(document_id, user_id)  # checks the right to read it
        can_manage = document.my_role in _MANAGING_ROLES
        request = await self._repository.find(document.id)
        recipients = [] if request is None else await self._repository.recipients(request.id)
        mine = next((row for row in recipients if row.user_id == user_id), None)
        result = {
            "can_manage": can_manage, "is_requested": request is not None,
            "due_date": None if request is None else request.due_date,
            "is_mine": mine is not None, "my_read_at": None if mine is None else mine.read_at,
            "total": len(recipients), "read_count": sum(row.read_at is not None for row in recipients),
            "recipients": [], "candidates": [],
        }
        # who has or has not read is only for those who may publish
        if can_manage:
            asked = {row.user_id for row in recipients}
            readers = await self._repository.readers(document.org_id, document.kb_id)
            result["recipients"] = recipients
            result["candidates"] = [
                {"user_id": row.id, "full_name": row.full_name} for row in readers
                if row.id not in asked and row.id != user_id
            ]
        return result

    async def ask(self, document_id, user_id, wanted: list, due_date: date | None) -> None:
        """An empty list means everyone who may read the document."""
        document = await self._require_manager(document_id, user_id)
        if due_date is not None and due_date < date.today():
            raise Invalid("Hạn đọc không được ở quá khứ")
        readers = [row.id for row in await self._repository.readers(document.org_id, document.kb_id)]
        if any(item not in readers for item in wanted):
            raise Invalid("Có người không được đọc tài liệu này")
        chosen = [item for item in (wanted or readers) if item != user_id]
        if not chosen:
            raise Invalid("Chưa có ai để yêu cầu đọc")
        await self._repository.save(document.id, user_id, due_date, chosen)
        await self._tell(document, user_id, chosen, f"yêu cầu bạn đọc “{document.name}”")
        await self._audit.add(document.org_id, user_id, "document.read_requested", document.kb_id, document.name)

    async def confirm(self, document_id, user_id) -> None:
        await self._documents.get(document_id, user_id)
        request = await self._require_request(document_id)
        if user_id not in {row.user_id for row in await self._repository.recipients(request.id)}:
            raise PermissionDenied("Bạn không nằm trong danh sách cần đọc")
        await self._repository.confirm(request.id, user_id)

    async def remind(self, document_id, user_id) -> None:
        document = await self._require_manager(document_id, user_id)
        request = await self._require_request(document_id)
        unread = [row.user_id for row in await self._repository.recipients(request.id) if row.read_at is None]
        await self._tell(document, user_id, unread, f"nhắc bạn đọc “{document.name}”")

    async def cancel(self, document_id, user_id) -> None:
        await self._require_manager(document_id, user_id)
        request = await self._require_request(document_id)
        await self._repository.remove(request.id)

    async def _require_manager(self, document_id, user_id):
        document = await self._documents.get(document_id, user_id)
        if document.my_role not in _MANAGING_ROLES:
            raise PermissionDenied("Chỉ người biên tập kho được yêu cầu đọc")
        return document

    async def _require_request(self, document_id):
        request = await self._repository.find(document_id)
        if request is None:
            raise NotFound("Tài liệu này không có yêu cầu đọc")
        return request

    async def _tell(self, document, actor_id, recipients: list, what: str) -> None:
        link = f"/documents/{document.id}"
        await self._notifications.send(document.org_id, actor_id, set(recipients), "read", what, link)
