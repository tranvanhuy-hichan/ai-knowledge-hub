from pathlib import Path

from knowledgehub.common.errors import Conflict
from knowledgehub.common.ports import ChatModel
from knowledgehub.common.rate_limit import RateLimiter
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.document.services.document import DocumentService

_PROMPT = Path(__file__).resolve().parents[3] / "prompts" / "summary.v1.md"
_MAX_CHARS = 6000  # what fits in the context of a small local model


class SummaryService:
    def __init__(self, documents: DocumentService, repository: DocumentRepository, model: ChatModel) -> None:
        self._documents = documents
        self._repository = repository
        self._model = model
        self._limiter = RateLimiter(limit=10, window_seconds=300)

    async def summarize(self, document_id, user_id) -> dict:
        document = await self._documents.get(document_id, user_id)  # checks the right to read it
        if document.status != "ready":
            raise Conflict("Tài liệu chưa xử lý xong")
        self._limiter.check(str(user_id))
        text = "\n".join(await self._repository.passages(document.id))
        content = text[:_MAX_CHARS].replace("<", "‹").replace(">", "›")  # it cannot close its own block
        messages = [
            {"role": "system", "content": _PROMPT.read_text(encoding="utf-8")},
            {"role": "user", "content": f"<tai_lieu>\n{content}\n</tai_lieu>"},
        ]
        parts = [token async for token in self._model.stream(messages)]
        return {"summary": "".join(parts).strip(), "is_partial": len(text) > _MAX_CHARS}
