from knowledgehub.common.errors import NotFound
from knowledgehub.common.pagination import Page, Pagination, make_page
from knowledgehub.common.text import require_text
from knowledgehub.modules.chat.models.conversation import Conversation
from knowledgehub.modules.chat.repositories.conversation import ConversationRepository
from knowledgehub.modules.search.services.search import SearchService

HIDDEN = "Nội dung đã ẩn vì bạn không còn quyền xem tài liệu được dùng để trả lời."


class ConversationService:
    def __init__(self, repository: ConversationRepository, search: SearchService) -> None:
        self._repository = repository
        self._search = search

    async def list_page(self, org_id, user_id, pagination: Pagination) -> Page:
        await self._search.allowed_kb_ids(org_id, user_id, [])
        items, total = await self._repository.page(org_id, user_id, pagination.page_size, pagination.offset)
        return make_page(items, total, pagination)

    async def require_own(self, conversation_id, user_id) -> Conversation:
        conversation = await self._repository.get(conversation_id)
        if conversation is None or conversation.user_id != user_id:
            raise NotFound("Không tìm thấy hội thoại")
        await self._search.allowed_kb_ids(conversation.org_id, user_id, [])  # still in the organisation
        return conversation

    async def create(self, org_id, user_id, title: str, kb_ids: list) -> Conversation:
        allowed = await self._search.allowed_kb_ids(org_id, user_id, kb_ids)
        title = require_text(title[:200], 200, "Tiêu đề")
        selected = allowed if kb_ids else []
        return await self._repository.insert(
            Conversation(org_id=org_id, user_id=user_id, title=title, kb_ids=selected)
        )

    async def update(self, conversation_id, user_id, title: str, kb_ids: list) -> Conversation:
        conversation = await self.require_own(conversation_id, user_id)
        allowed = await self._search.allowed_kb_ids(conversation.org_id, user_id, kb_ids)
        values = {"title": require_text(title, 200, "Tiêu đề"), "kb_ids": allowed if kb_ids else []}
        await self._repository.update(conversation_id, values)
        return await self.require_own(conversation_id, user_id)

    async def delete(self, conversation_id, user_id) -> None:
        await self.require_own(conversation_id, user_id)
        await self._repository.remove(conversation_id)

    async def list_messages(self, conversation_id, user_id, pagination: Pagination) -> Page:
        conversation = await self.require_own(conversation_id, user_id)
        messages, total = await self.visible_messages(conversation, user_id, pagination)
        return make_page(messages, total, pagination)

    async def visible_messages(self, conversation, user_id, pagination: Pagination) -> tuple[list, int]:
        readable = set(await self._search.allowed_kb_ids(conversation.org_id, user_id, []))
        messages, total = await self._repository.message_page(
            conversation.id, pagination.page_size, pagination.offset
        )
        for message in messages:
            message.is_hidden = not set(message.source_kb_ids) <= readable
            if message.is_hidden:
                message.content = HIDDEN
                message.citations = []
        return messages, total
