"""The only place that answers who may do what with which knowledge base."""

from knowledgehub.common.errors import NotFound, PermissionDenied
from knowledgehub.modules.knowledge_base.models.knowledge_base import KB_ROLES, KnowledgeBase
from knowledgehub.modules.knowledge_base.repositories.knowledge_base import KnowledgeBaseRepository
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES
from knowledgehub.modules.organization.services.organization import OrganizationService


class AccessService:
    def __init__(self, repository: KnowledgeBaseRepository, organizations: OrganizationService) -> None:
        self._repository = repository
        self._organizations = organizations

    async def readable_kb_ids(self, org_id, user_id) -> list:
        org_role = await self._organizations.require_member(org_id, user_id)
        return await self._repository.readable_ids(org_id, user_id, org_role in ADMIN_ROLES)

    async def require_kb(self, kb_id, user_id, needed: str = "viewer") -> KnowledgeBase:
        kb = await self._repository.get(kb_id)
        if kb is None:
            raise NotFound("Không tìm thấy kho tri thức")
        role = await self._role_in(kb, user_id)
        if role is None:
            raise NotFound("Không tìm thấy kho tri thức")
        if KB_ROLES.index(role) < KB_ROLES.index(needed):
            raise PermissionDenied("Bạn không có quyền làm việc này trong kho")
        kb.my_role = role
        return kb

    async def _role_in(self, kb: KnowledgeBase, user_id) -> str | None:
        org_role = await self._organizations.require_member(kb.org_id, user_id)
        if org_role in ADMIN_ROLES:
            return "manager"
        role = await self._repository.role_of(kb.id, user_id)
        if role is None and kb.visibility == "organization":
            return "viewer"
        return role
