"""The content decides what a file is; the name is only believed when the content agrees."""

import io
import zipfile

from knowledgehub.common.errors import UnsupportedFile

_OFFICE_FOLDERS = {"docx": "word/", "xlsx": "xl/", "pptx": "ppt/"}
_PLAIN = ("txt", "md")
_UNSUPPORTED = "Chỉ nhận PDF, DOCX, XLSX, PPTX, TXT, MD đúng định dạng"


def detect_extension(name: str, data: bytes) -> str:
    extension = name.rsplit(".", 1)[-1].lower()
    if extension == "pdf" and data.startswith(b"%PDF-"):
        return extension
    if extension in _OFFICE_FOLDERS and _is_office(data, _OFFICE_FOLDERS[extension]):
        return extension
    if extension in _PLAIN and _is_text(data):
        return extension
    raise UnsupportedFile(_UNSUPPORTED)


def _is_office(data: bytes, folder: str) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = archive.namelist()
    except zipfile.BadZipFile:
        return False
    return "[Content_Types].xml" in names and any(item.startswith(folder) for item in names)


def _is_text(data: bytes) -> bool:
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return False
    return True
