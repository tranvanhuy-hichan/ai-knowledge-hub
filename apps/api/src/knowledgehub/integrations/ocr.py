"""Reads scanned PDF pages with the tools of the system: pdftoppm (poppler) and tesseract."""

import subprocess
import tempfile
from pathlib import Path

from knowledgehub.common.errors import Invalid

_LANGUAGES = "vie+eng"
_DPI = "200"
_TIMEOUT_SECONDS = 120


def read_pages(pdf: bytes, page_numbers: list[int]) -> dict[int, str]:
    """The text seen on each of the given pages (numbered from 1)."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "input.pdf"
        source.write_bytes(pdf)
        return {number: _read_page(source, number) for number in page_numbers}


def _read_page(source: Path, number: int) -> str:
    image = source.with_name(f"page-{number}")
    page = str(number)
    _run(["pdftoppm", "-r", _DPI, "-f", page, "-l", page, "-png", "-singlefile", str(source), str(image)])
    picture = image.with_suffix(".png")
    text = _run(["tesseract", str(picture), "stdout", "-l", _LANGUAGES])
    picture.unlink()
    return text.strip()


def _run(command: list[str]) -> str:
    try:
        done = subprocess.run(command, check=True, capture_output=True, timeout=_TIMEOUT_SECONDS)
    except FileNotFoundError as error:
        raise Invalid("Máy chủ chưa cài công cụ OCR (tesseract, poppler-utils)") from error
    except subprocess.SubprocessError as error:
        raise Invalid("Không nhận dạng được chữ trong tệp quét") from error
    return done.stdout.decode("utf-8", errors="replace")
