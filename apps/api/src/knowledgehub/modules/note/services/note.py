import html
import re

from knowledgehub.common.database import utc_now
from knowledgehub.common.errors import Invalid, NotFound
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.text import fold, require_text
from knowledgehub.modules.note.models.note import NOTE_COLORS, Note
from knowledgehub.modules.note.repositories.note import NoteRepository
from knowledgehub.modules.organization.services.organization import OrganizationService

_MAX_CONTENT = 100_000
_TAG = re.compile(r"<[^>]*>")


class NoteService:
    def __init__(self, repository: NoteRepository, organizations: OrganizationService) -> None:
        self._repository = repository
        self._organizations = organizations

    async def list_page(self, org_id, user_id, keyword: str, pagination: Pagination) -> Page:
        await self._organizations.require_member(org_id, user_id)
        items, total = await self._repository.page(
            org_id, user_id, keyword, pagination.page_size, pagination.offset
        )
        return make_page(items, total, pagination)

    async def get(self, note_id, user_id) -> Note:
        note = await self._repository.get(note_id)
        if note is None or note.user_id != user_id:
            raise NotFound("Không tìm thấy ghi chú")
        await self._organizations.require_member(note.org_id, user_id)
        return note

    async def create(self, org_id, user_id, fields: dict) -> Note:
        await self._organizations.require_member(org_id, user_id)
        note = Note(org_id=org_id, user_id=user_id, **_clean(fields))
        return await self._repository.insert(note)

    async def update(self, note_id, user_id, fields: dict) -> Note:
        await self.get(note_id, user_id)
        values = _clean(fields)
        values["updated_at"] = utc_now()
        await self._repository.update(note_id, values)
        return await self.get(note_id, user_id)

    async def delete(self, note_id, user_id) -> None:
        await self.get(note_id, user_id)
        await self._repository.remove(note_id)


def _clean(fields: dict) -> dict:
    title = require_text(fields["title"], 200, "Tiêu đề")
    content = fields["content"]
    if len(content) > _MAX_CONTENT:
        raise Invalid("Ghi chú quá dài")
    if fields["color"] not in NOTE_COLORS:
        raise Invalid("Màu không hợp lệ")
    # searched as words: the tags of the editor must not match
    words = html.unescape(_TAG.sub(" ", content))
    return {
        "title": title, "content": content, "is_pinned": fields["is_pinned"], "color": fields["color"],
        "search_text": fold(f"{title}\n{words}"),
    }
