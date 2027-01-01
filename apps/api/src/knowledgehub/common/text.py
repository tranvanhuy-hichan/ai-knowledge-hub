import re
import unicodedata

from knowledgehub.common.errors import Invalid

_WORD = re.compile(r"[a-z0-9]+")


def fold(text: str) -> str:
    """Lower case without Vietnamese accents, so that typing with or without them finds the same thing."""
    decomposed = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    kept = [char for char in decomposed if unicodedata.category(char) != "Mn"]
    return "".join(kept)


def words(text: str) -> list[str]:
    return _WORD.findall(fold(text))


def like_pattern(keyword: str) -> str:
    escaped = fold(keyword.strip()).replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def require_text(value: str, max_length: int, label: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise Invalid(f"{label} không được để trống")
    if len(cleaned) > max_length:
        raise Invalid(f"{label} dài tối đa {max_length} ký tự")
    return cleaned
