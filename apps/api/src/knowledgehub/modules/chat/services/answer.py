from collections.abc import AsyncIterator

from knowledgehub.common.errors import ModelUnavailable
from knowledgehub.common.pagination import Pagination
from knowledgehub.common.ports import ChatModel
from knowledgehub.common.rate_limit import RateLimiter
from knowledgehub.common.text import require_text
from knowledgehub.modules.chat.models.conversation import Citation, Message
from knowledgehub.modules.chat.repositories.conversation import ConversationRepository
from knowledgehub.modules.chat.services.conversation import ConversationService
from knowledgehub.modules.chat.services.prompt import build_messages, cited_markers, plain_markers
from knowledgehub.modules.search.services.search import Hit, SearchService

NOT_FOUND = "Không tìm thấy thông tin này trong tài liệu."
_PASSAGES = 6


class AnswerService:
    def __init__(
        self,
        conversations: ConversationService,
        repository: ConversationRepository,
        search: SearchService,
        model: ChatModel,
    ) -> None:
        self._conversations = conversations
        self._repository = repository
        self._search = search
        self._model = model
        self._limiter = RateLimiter(limit=20, window_seconds=300)

    async def prepare(
        self, conversation_id, user_id, question: str, document_id=None
    ) -> AsyncIterator[tuple[str, object]]:
        """Checks happen here, before the response starts; the events come from the returned generator."""
        conversation = await self._conversations.require_own(conversation_id, user_id)
        question = require_text(question, 2000, "Câu hỏi")
        self._limiter.check(str(user_id))
        history, _ = await self._conversations.visible_messages(conversation, user_id, Pagination(1, 6))
        history = [message for message in history if not message.is_hidden]
        await self._repository.add_message(
            Message(conversation_id=conversation.id, role="user", content=question), []
        )
        kb_ids = await self._search.allowed_kb_ids(conversation.org_id, user_id, conversation.kb_ids)
        return self._events(conversation, question, kb_ids, history, document_id)

    async def _events(self, conversation, question: str, kb_ids: list, history: list, document_id):
        try:
            previous = [message.content for message in history if message.role == "user"]
            hits = await self._search.find(kb_ids, question, _PASSAGES, document_id)
            if not hits and previous:
                hits = await self._search.find(kb_ids, f"{previous[-1]} {question}", _PASSAGES, document_id)
            if not hits and document_id is not None:
                # "what is this about?" matches no passage: read the chosen document from its start
                hits = await self._search.opening(kb_ids, document_id, _PASSAGES)
            yield "sources", _sources(hits)
            parts: list[str] = []
            if hits:
                async for token in self._model.stream(build_messages(question, hits, history)):
                    parts.append(token)
                    yield "token", {"text": token}
            else:
                parts.append(NOT_FOUND)
                yield "token", {"text": NOT_FOUND}
            message = await self._save(conversation.id, "".join(parts), hits)
            yield "done", {"messageId": str(message.id), "citations": [item.marker for item in message.citations]}
        except ModelUnavailable as error:
            yield "error", {"detail": str(error)}

    async def _save(self, conversation_id, answer: str, hits: list[Hit]) -> Message:
        answer = plain_markers(answer)
        citations = []
        for marker in cited_markers(answer, len(hits)):
            hit = hits[marker - 1]
            citations.append(Citation(
                marker=marker, document_id=hit.document_id, document_name=hit.document_name,
                page_number=hit.page_number, quote=hit.content[:600],
            ))
        message = Message(
            conversation_id=conversation_id, role="assistant", content=answer, model=self._model.model,
            source_kb_ids=sorted({hit.kb_id for hit in hits}),
        )
        return await self._repository.add_message(message, citations)


def _sources(hits: list[Hit]) -> list[dict]:
    sources = []
    for marker, hit in enumerate(hits, start=1):
        sources.append({
            "marker": marker, "documentId": str(hit.document_id), "documentName": hit.document_name,
            "pageNumber": hit.page_number,
        })
    return sources
