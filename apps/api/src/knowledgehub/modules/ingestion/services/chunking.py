import re

CHUNK_WORDS = 350
OVERLAP_WORDS = 50
_SPACES = re.compile(r"\s+")


def split_pages(pages: list[str]) -> list[tuple[int, str]]:
    """(page number, text) pieces. A piece never crosses a page, so every citation has one page."""
    pieces = []
    for number, page in enumerate(pages, start=1):
        words = _SPACES.sub(" ", page.replace("\x00", "")).strip().split(" ")
        if words == [""]:
            continue
        step = CHUNK_WORDS - OVERLAP_WORDS
        for start in range(0, len(words), step):
            piece = " ".join(words[start : start + CHUNK_WORDS])
            pieces.append((number, piece))
            if start + CHUNK_WORDS >= len(words):
                break
    return pieces
