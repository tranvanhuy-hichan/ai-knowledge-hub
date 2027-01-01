"""What counts as a subject, and where it is mentioned. No model, no database."""

import json
import re
import unicodedata
from dataclasses import dataclass

from knowledgehub.modules.wiki.models.wiki import KINDS

_MAX_NAME = 80
_MAX_SUMMARY = 300
_MAX_HEADING = 120
_MAX_EXCERPTS = 12
_MAX_EXCERPT = 600
_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
# how people are addressed is not part of their name
_HONORIFICS = (
    "chủ tịch nước", "tổng bí thư", "thủ tướng", "bộ trưởng", "chủ tịch", "giám đốc", "kế toán trưởng",
    "trưởng phòng", "đồng chí", "đại tướng", "giáo sư", "tiến sĩ", "bác", "ông", "bà", "anh", "chị",
)
_PROJECT_WORDS = ("Dự án ", "Kế hoạch ", "Chương trình ", "Đề án ")
# written in capitals in every official paper, about no one in particular
_IGNORED = {"cộng hòa xã hội chủ nghĩa việt nam", "độc lập - tự do - hạnh phúc"}


@dataclass
class Found:
    title: str
    key: str
    kind: str
    summary: str


def normalise(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def key_of(title: str) -> str:
    return " ".join(normalise(title).lower().split())


def pattern_of(title: str) -> re.Pattern:
    """The name as whole words, whatever its capitals and however the line was wrapped."""
    words = [re.escape(word) for word in normalise(title).split()]
    return re.compile(r"(?<!\w)" + r"\s+".join(words) + r"(?!\w)", re.IGNORECASE)


def parse_answer(answer: str, source: str) -> list[Found]:
    """What the model listed, without what it made up or what is not a proper name."""
    start, end = answer.find("["), answer.rfind("]")
    if start < 0 or end < start:
        return []
    try:
        items = json.loads(answer[start : end + 1])
    except ValueError:
        return []
    found: dict[str, Found] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        kind = item.get("type") if item.get("type") in KINDS else "other"
        title = _clean_name(str(item.get("name") or ""), kind)
        if not title or not pattern_of(title).search(source):
            continue
        summary = " ".join(str(item.get("summary") or "").split())[:_MAX_SUMMARY]
        found.setdefault(key_of(title), Found(title, key_of(title), kind, summary))
    return list(found.values())


def _clean_name(name: str, kind: str) -> str:
    title = " ".join(normalise(name).split()).strip(" .,;:\"'“”()[]")
    if kind == "person":
        title = _without_honorific(title)
    if len(title) > _MAX_NAME or key_of(title) in _IGNORED:
        return ""
    # a proper name has at least two capitalised words ("Kế toán trưởng" has one), or is an abbreviation
    capitals = [word for word in title.split() if word[:1].isupper()]
    is_abbreviation = title.isalpha() and title.isupper() and len(title) >= 3
    # a project is often written with one capital only: "Kế hoạch chuyển đổi số"
    is_project = kind == "project" and title.startswith(_PROJECT_WORDS) and len(title.split()) >= 3
    if len(capitals) < 2 and not is_abbreviation and not is_project:
        return ""
    return title


def _without_honorific(title: str) -> str:
    for honorific in _HONORIFICS:
        rest = title[len(honorific) :].strip()
        if title.lower().startswith(honorific + " ") and len(rest.split()) >= 2:
            return _without_honorific(rest)
    return title


def heading_of(pages: list[tuple[int, str]]) -> str:
    """The title a document gives itself: its first line with words."""
    for _, content in pages:
        for line in normalise(content).split("\n"):
            text = " ".join(line.split()).lstrip("•·▪-–*# ")
            if any(char.isalpha() for char in text):
                return text[:_MAX_HEADING]
    return ""


def excerpts(pages: list[tuple[int, str]], title: str) -> list[dict]:
    """The lines that name the subject, word for word."""
    wanted = pattern_of(title)
    found: list[dict] = []
    seen: set[str] = set()
    for number, content in pages:
        for line in normalise(content).split("\n"):
            pieces = [line] if len(line) <= _MAX_EXCERPT else _SENTENCE_END.split(line)
            for piece in pieces:
                text = " ".join(piece.split()).lstrip("•·▪-–*# ")[:_MAX_EXCERPT]
                if text and text not in seen and wanted.search(text):
                    seen.add(text)
                    found.append({"page_number": number, "text": text})
                    if len(found) == _MAX_EXCERPTS:
                        return found
    return found
