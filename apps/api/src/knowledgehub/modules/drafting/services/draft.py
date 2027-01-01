from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import Invalid, NotFound
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.text import fold, require_text
from knowledgehub.modules.drafting.models.draft import Draft
from knowledgehub.modules.drafting.repositories.draft import DraftRepository
from knowledgehub.modules.organization.services.organization import OrganizationService

_MAX_CONTENT = 500_000


class SavedDraftService:
    def __init__(self, repository: DraftRepository, organizations: OrganizationService) -> None:
        self._repository = repository
        self._organizations = organizations

    async def list_page(self, org_id, user_id, keyword: str, pagination: Pagination) -> Page:
        await self._organizations.require_member(org_id, user_id)
        items, total = await self._repository.page(
            org_id, user_id, keyword, pagination.page_size, pagination.offset
        )
        return make_page(items, total, pagination)

    async def get(self, draft_id, user_id) -> Draft:
        draft = await self._repository.get(draft_id)
        if draft is None or draft.user_id != user_id:
            raise NotFound("Không tìm thấy văn bản")
        await self._organizations.require_member(draft.org_id, user_id)
        return draft

    async def create(self, org_id, user_id, title: str, kind: str, content: str) -> Draft:
        await self._organizations.require_member(org_id, user_id)
        kind = require_text(kind, 40, "Loại văn bản")
        draft = Draft(org_id=org_id, user_id=user_id, kind=kind, **_clean(title, content))
        return await self._repository.insert(draft)

    async def update(self, draft_id, user_id, title: str, content: str) -> Draft:
        await self.get(draft_id, user_id)
        values = _clean(title, content)
        values["updated_at"] = utc_now()
        await self._repository.update(draft_id, values)
        return await self.get(draft_id, user_id)

    async def delete(self, draft_id, user_id) -> None:
        await self.get(draft_id, user_id)
        await self._repository.remove(draft_id)


def _clean(title: str, content: str) -> dict:
    title = require_text(title, 200, "Tên văn bản")
    if len(content) > _MAX_CONTENT:
        raise Invalid("Văn bản quá dài")
    return {"title": title, "content": content, "search_text": fold(title)[:200]}
