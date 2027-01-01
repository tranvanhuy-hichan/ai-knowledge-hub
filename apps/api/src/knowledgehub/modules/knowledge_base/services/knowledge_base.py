from knowledgehub.common.errors import Invalid
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.text import fold, require_text
from knowledgehub.modules.audit.repositories.audit import AuditRepository
from knowledgehub.modules.knowledge_base.models.knowledge_base import COLORS, KB_ROLES, VISIBILITIES, KnowledgeBase
from knowledgehub.modules.knowledge_base.repositories.knowledge_base import KnowledgeBaseRepository
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.notification.services.notification import NotificationService
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES
from knowledgehub.modules.organization.services.organization import OrganizationService


class KnowledgeBaseService:
    def __init__(
        self,
        repository: KnowledgeBaseRepository,
        access: AccessService,
        organizations: OrganizationService,
        audit: AuditRepository,
        notifications: NotificationService,
    ) -> None:
        self._repository = repository
        self._access = access
        self._organizations = organizations
        self._audit = audit
        self._notifications = notifications

    async def list_page(self, org_id, user_id, keyword: str, shared_only: bool, pagination: Pagination) -> Page:
        role = await self._organizations.require_member(org_id, user_id)
        items, total = await self._repository.page(
            org_id, user_id, role in ADMIN_ROLES, keyword, shared_only,
            pagination.page_size, pagination.offset
        )
        return make_page(items, total, pagination)

    async def get(self, kb_id, user_id) -> KnowledgeBase:
        kb = await self._access.require_kb(kb_id, user_id)
        kb.document_count = await self._repository.count_documents(kb_id)
        return kb

    async def create(self, org_id, user_id, name: str, description: str, color: str, visibility: str):
        await self._organizations.require_member(org_id, user_id)
        values = _clean(name, description, color, visibility)
        kb = await self._repository.insert(KnowledgeBase(org_id=org_id, created_by=user_id, **values))
        await self._audit.add(org_id, user_id, "kb.created", kb.id, kb.name)
        kb.document_count = 0
        kb.my_role = "manager"
        return kb

    async def update(self, kb_id, user_id, name: str, description: str, color: str, visibility: str):
        kb = await self._access.require_kb(kb_id, user_id, "manager")
        await self._repository.update(kb_id, _clean(name, description, color, visibility))
        await self._audit.add(kb.org_id, user_id, "kb.updated", kb_id, name)
        return await self.get(kb_id, user_id)

    async def delete(self, kb_id, user_id) -> None:
        kb = await self._access.require_kb(kb_id, user_id, "manager")
        await self._repository.soft_delete(kb_id)
        await self._audit.add(kb.org_id, user_id, "kb.deleted", kb_id, kb.name)

    async def list_members(self, kb_id, user_id) -> list:
        await self._access.require_kb(kb_id, user_id, "manager")
        return await self._repository.members(kb_id)

    async def share(self, kb_id, actor_id, user_id, role: str) -> None:
        kb = await self._access.require_kb(kb_id, actor_id, "manager")
        if role not in KB_ROLES:
            raise Invalid("Vai trò không hợp lệ")
        await self._organizations.require_member(kb.org_id, user_id)
        await self._repository.save_member(kb_id, user_id, role)
        await self._audit.add(kb.org_id, actor_id, "kb.shared", kb_id, kb.name)
        title = f"cấp cho bạn quyền dùng kho “{kb.name}”"
        await self._notifications.send(kb.org_id, actor_id, {user_id}, "share", title, f"/knowledge-bases/{kb_id}")

    async def unshare(self, kb_id, actor_id, user_id) -> None:
        kb = await self._access.require_kb(kb_id, actor_id, "manager")
        await self._repository.remove_member(kb_id, user_id)
        await self._audit.add(kb.org_id, actor_id, "kb.unshared", kb_id, kb.name)


def _clean(name: str, description: str, color: str, visibility: str) -> dict:
    name = require_text(name, 120, "Tên kho")
    if color not in COLORS:
        raise Invalid("Màu không hợp lệ")
    if visibility not in VISIBILITIES:
        raise Invalid("Chế độ chia sẻ không hợp lệ")
    return {
        "name": name,
        "search_name": fold(name),
        "description": description.strip()[:500],
        "color": color,
        "visibility": visibility,
    }
