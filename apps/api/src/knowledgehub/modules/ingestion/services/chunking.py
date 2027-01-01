import re

CHUNK_WORDS = 350
OVERLAP_WORDS = 50
_WORD_AND_GAP = re.compile(r"(\S+)(\s*)")


def _words(page: str) -> list[str]:
    """Each word with what follows it. Line ends are kept: they are all that is left of a table's rows."""
    found = _WORD_AND_GAP.findall(page.replace("\x00", ""))
    return [word + ("\n" if "\n" in gap else " ") for word, gap in found]


def split_pages(pages: list[str]) -> list[tuple[int, str]]:
    """(page number, text) pieces. A piece never crosses a page, so every citation has one page."""
    pieces = []
    for number, page in enumerate(pages, start=1):
        words = _words(page)
        if not words:
            continue
        step = CHUNK_WORDS - OVERLAP_WORDS
        for start in range(0, len(words), step):
            piece = "".join(words[start : start + CHUNK_WORDS]).rstrip()
            pieces.append((number, piece))
            if start + CHUNK_WORDS >= len(words):
                break
    return pieces
