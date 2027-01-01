from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.modules.audit.repositories.audit import AuditRepository, Scope
from knowledgehub.modules.dashboard.repositories.dashboard import DashboardRepository
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.knowledge_base.services.access import AccessService
from knowledgehub.modules.organization.models.organization import ADMIN_ROLES
from knowledgehub.modules.organization.services.organization import OrganizationService

_RECENT = 6


class DashboardService:
    def __init__(
        self,
        repository: DashboardRepository,
        documents: DocumentRepository,
        audit: AuditRepository,
        access: AccessService,
        organizations: OrganizationService,
    ) -> None:
        self._repository = repository
        self._documents = documents
        self._audit = audit
        self._access = access
        self._organizations = organizations

    async def activity(self, org_id, user_id, filters: dict, pagination: Pagination) -> Page:
        scope = await self._scope(org_id, user_id)
        items, total = await self._audit.page(org_id, scope, filters, pagination.page_size, pagination.offset)
        return make_page(items, total, pagination)

    async def summary(self, org_id, user_id) -> dict:
        scope = await self._scope(org_id, user_id)
        kb_ids = scope.kb_ids
        counts = await self._repository.counts(org_id, user_id, kb_ids)
        counts["knowledge_bases"] = len(kb_ids)
        recent_documents, _ = await self._documents.page(kb_ids, "", "", "", _RECENT, 0)
        activity = await self._audit.recent(org_id, scope, _RECENT)
        return {"counts": counts, "recent_documents": recent_documents, "activity": activity}

    async def _scope(self, org_id, user_id) -> Scope:
        role = await self._organizations.require_member(org_id, user_id)
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        return Scope(user_id, role in ADMIN_ROLES, kb_ids)
