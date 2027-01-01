from collections.abc import AsyncIterator
from pathlib import Path

from knowledgehub.common.errors import Invalid, ModelUnavailable
from knowledgehub.common.ports import ChatModel, WordWriter
from knowledgehub.common.rate_limit import RateLimiter
from knowledgehub.common.text import require_text
from knowledgehub.modules.assistant.services.tags import block
from knowledgehub.modules.search.services.search import SearchService

KINDS = ("Thông báo", "Công văn", "Báo cáo", "Kế hoạch", "Tờ trình", "Quyết định", "Biên bản", "Email", "Văn bản")
ACTIONS = {
    "formal": "Viết lại cho trang trọng, đúng văn phong hành chính.",
    "shorten": "Rút gọn, giữ đủ các ý chính.",
    "expand": "Viết chi tiết và đầy đủ hơn, không thêm số liệu mới.",
    "proofread": "Chỉ sửa lỗi chính tả, dấu câu và ngữ pháp.",
}
_PROMPTS = Path(__file__).resolve().parents[3] / "prompts"
_MAX_REWRITE_CHARS = 4000
_PASSAGES = 5
_MAX_EXPORT_CHARS = 500_000


class DraftService:
    def __init__(self, search: SearchService, model: ChatModel, writer: WordWriter) -> None:
        self._search = search
        self._model = model
        self._writer = writer
        self._limiter = RateLimiter(limit=10, window_seconds=300)

    async def prepare(self, org_id, user_id, kind: str, request: str) -> AsyncIterator[tuple[str, object]]:
        """Checks happen here, before the response starts; the events come from the returned generator."""
        if kind not in KINDS:
            raise Invalid("Loại văn bản không hợp lệ")
        request = require_text(request, 2000, "Yêu cầu")
        kb_ids = await self._search.allowed_kb_ids(org_id, user_id, [])
        self._limiter.check(str(user_id))
        return self._events(kb_ids, kind, request)

    async def rewrite(self, org_id, user_id, action: str, text: str) -> AsyncIterator[tuple[str, object]]:
        if action not in ACTIONS:
            raise Invalid("Yêu cầu chỉnh sửa không hợp lệ")
        text = require_text(text, _MAX_REWRITE_CHARS, "Đoạn cần sửa")
        await self._search.allowed_kb_ids(org_id, user_id, [])  # members only
        self._limiter.check(str(user_id))
        messages = [
            {"role": "system", "content": (_PROMPTS / "rewrite.v1.md").read_text(encoding="utf-8")},
            {"role": "user", "content": f"Yêu cầu: {ACTIONS[action]}\n<doan_van>\n{_defuse(text)}\n</doan_van>"},
        ]
        return self._answer(messages)

    async def _answer(self, messages: list[dict]):
        try:
            async for token in self._model.stream(messages):
                yield "token", {"text": token}
            yield "done", {}
        except ModelUnavailable as error:
            yield "error", {"detail": str(error)}

    async def _events(self, kb_ids: list, kind: str, request: str):
        try:
            hits = await self._search.find(kb_ids, request, _PASSAGES)
            yield "sources", [{"documentId": str(hit.document_id), "documentName": hit.document_name} for hit in hits]
            passages = "\n".join(block(hit.document_name, hit.content) for hit in hits)
            messages = [
                {"role": "system", "content": (_PROMPTS / "draft.v1.md").read_text(encoding="utf-8") + "\n" + passages},
                {"role": "user", "content": f"Loại văn bản: {kind}\nYêu cầu: {request}"},
            ]
            async for token in self._model.stream(messages):
                yield "token", {"text": token}
            yield "done", {}
        except ModelUnavailable as error:
            yield "error", {"detail": str(error)}

    async def to_word(self, content: str) -> bytes:
        return await self._writer.write(require_text(content, _MAX_EXPORT_CHARS, "Nội dung"))


def _defuse(text: str) -> str:
    """The text cannot close its own block."""
    return text.replace("<", "‹").replace(">", "›")
