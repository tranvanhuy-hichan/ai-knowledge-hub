import difflib
import re
from pathlib import Path

from knowledgehub.common.errors import Conflict, Invalid
from knowledgehub.common.ports import ChatModel
from knowledgehub.common.rate_limit import RateLimiter
from knowledgehub.modules.assistant.services.tags import block
from knowledgehub.modules.document.repositories.document import DocumentRepository
from knowledgehub.modules.document.services.document import DocumentService

_PROMPT = Path(__file__).resolve().parents[3] / "prompts" / "compare.v1.md"
_MAX_CHARS = 3000  # each: two documents share the context of a small model
_MAX_LINES = 100
_SENTENCE_END = re.compile(r"(?<=[.;:!?])\s+|\n+")


class CompareService:
    def __init__(self, documents: DocumentService, repository: DocumentRepository, model: ChatModel) -> None:
        self._documents = documents
        self._repository = repository
        self._model = model
        self._limiter = RateLimiter(limit=10, window_seconds=300)

    async def compare(self, first_id, second_id, user_id) -> dict:
        if first_id == second_id:
            raise Invalid("Hãy chọn hai tài liệu khác nhau")
        first, first_text = await self._read(first_id, user_id)
        second, second_text = await self._read(second_id, user_id)
        self._limiter.check(str(user_id))
        content = block(first.name, first_text[:_MAX_CHARS]) + "\n" + block(second.name, second_text[:_MAX_CHARS])
        messages = [
            {"role": "system", "content": _PROMPT.read_text(encoding="utf-8")},
            {"role": "user", "content": content},
        ]
        parts = [token async for token in self._model.stream(messages)]
        only_first, only_second = _differences(first_text, second_text)
        return {
            "analysis": "".join(parts).strip(),
            "is_partial": max(len(first_text), len(second_text)) > _MAX_CHARS,
            "only_first": only_first,
            "only_second": only_second,
        }

    async def _read(self, document_id, user_id):
        document = await self._documents.get(document_id, user_id)  # checks the right to read it
        if document.status != "ready":
            raise Conflict(f"Tài liệu {document.name} chưa xử lý xong")
        return document, "\n".join(await self._repository.passages(document.id))


def _sentences(text: str) -> list[str]:
    """Chunks overlap, so a sentence can come twice: keep the first."""
    found = (part.strip() for part in _SENTENCE_END.split(text))
    return list(dict.fromkeys(part for part in found if part))


def _differences(first: str, second: str) -> tuple[list[str], list[str]]:
    """Exact, without the model: the sentences that only one of the two has."""
    left, right = _sentences(first), _sentences(second)
    only_left: list[str] = []
    only_right: list[str] = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=left, b=right, autojunk=False).get_opcodes():
        if tag != "equal":
            only_left.extend(left[i1:i2])
            only_right.extend(right[j1:j2])
    return only_left[:_MAX_LINES], only_right[:_MAX_LINES]
