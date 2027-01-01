import re
from pathlib import Path

from knowledgehub.modules.search.services.search import Hit

_PROMPT = Path(__file__).resolve().parents[3] / "prompts" / "answer.v1.md"
_MARKER = re.compile(r"\[(\d{1,2})\]")
_DECORATED = re.compile(r"\[\s*(?:G|Đoạn|Tài liệu|Nguồn)\s*(\d{1,2})\s*\]", re.IGNORECASE)
_HISTORY = 6


def build_messages(question: str, hits: list[Hit], history: list) -> list[dict]:
    blocks = []
    for number, hit in enumerate(hits, start=1):
        content = hit.content.replace("<", "‹").replace(">", "›")  # a document cannot close its own block
        blocks.append(f'<tai_lieu so="{number}" trang="{hit.page_number}">\n{content}\n</tai_lieu>')
    system = _PROMPT.read_text(encoding="utf-8") + "\n" + "\n".join(blocks)
    messages = [{"role": "system", "content": system}]
    for message in history[-_HISTORY:]:
        messages.append({"role": message.role, "content": message.content})
    messages.append({"role": "user", "content": question})
    return messages


def plain_markers(answer: str) -> str:
    return _DECORATED.sub(r"[\1]", answer)


def cited_markers(answer: str, hit_count: int) -> list[int]:
    """Only numbers that point to a passage that was really given."""
    found = {int(number) for number in _MARKER.findall(answer)}
    return sorted(number for number in found if 1 <= number <= hit_count)
