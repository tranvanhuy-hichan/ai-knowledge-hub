import asyncio
import io
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader

from knowledgehub.common.errors import Invalid
from knowledgehub.integrations import ocr

_PLAIN = {"txt", "md"}
_TIMEOUT_SECONDS = 120
# a page with less text than this is probably a picture, perhaps with only a stamp or signature line
_SCANNED_BELOW_CHARS = 200
_MAX_OCR_PAGES = 100


class DocumentTextExtractor:
    async def extract(self, data: bytes, extension: str) -> list[str]:
        return await asyncio.to_thread(self._extract, data, extension)

    async def to_pdf(self, data: bytes, extension: str) -> bytes:
        return await asyncio.to_thread(_convert_to_pdf, data, extension)

    def _extract(self, data: bytes, extension: str) -> list[str]:
        if extension in _PLAIN:
            return [data.decode("utf-8-sig")]
        if extension != "pdf":
            data = _convert_to_pdf(data, extension)
        reader = PdfReader(io.BytesIO(data))
        return _add_scanned_text(data, [page.extract_text() or "" for page in reader.pages])


def _add_scanned_text(pdf: bytes, pages: list[str]) -> list[str]:
    scanned = [number for number, text in enumerate(pages, start=1) if len(text.strip()) < _SCANNED_BELOW_CHARS]
    if len(scanned) > _MAX_OCR_PAGES:
        raise Invalid(f"Tệp quét dài hơn {_MAX_OCR_PAGES} trang, hãy chia nhỏ rồi tải lại")
    for number, seen in ocr.read_pages(pdf, scanned).items():
        # a short page of real text stays as it is: OCR only wins when it finds clearly more
        if len(seen) > 2 * len(pages[number - 1].strip()):
            pages[number - 1] = seen
    return pages


def _convert_to_pdf(data: bytes, extension: str) -> bytes:
    """LibreOffice gets its own profile and folder, so that two conversions never share state."""
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / f"input.{extension}"
        source.write_bytes(data)
        profile = f"-env:UserInstallation=file://{folder}/profile"
        command = ["soffice", profile, "--headless", "--convert-to", "pdf", "--outdir", folder, str(source)]
        try:
            subprocess.run(command, check=True, capture_output=True, timeout=_TIMEOUT_SECONDS)
        except (OSError, subprocess.SubprocessError) as error:
            raise Invalid("Không chuyển được tệp sang PDF") from error
        target = Path(folder) / "input.pdf"
        if not target.exists():
            raise Invalid("Không chuyển được tệp sang PDF")
        return target.read_bytes()
