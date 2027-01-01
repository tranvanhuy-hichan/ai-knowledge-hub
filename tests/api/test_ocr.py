import io

from PIL import Image, ImageDraw, ImageFont

_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_LINES = ["THÔNG BÁO NGHỈ LỄ", "Toàn thể cán bộ được nghỉ ngày 02 tháng 9.", "Phòng Hành chính trực cơ quan."]


def _scanned_pdf() -> bytes:
    """A page that is only a picture of text, the way a scanner delivers it."""
    page = Image.new("RGB", (1650, 1000), "white")
    draw = ImageDraw.Draw(page)
    for index, line in enumerate(_LINES):
        draw.text((120, 120 + index * 110), line, fill="black", font=ImageFont.truetype(_FONT, 48))
    buffer = io.BytesIO()
    page.save(buffer, "PDF", resolution=200)
    return buffer.getvalue()


def test_a_scanned_pdf_can_be_searched(api, office):
    files = {"file": ("quet.pdf", _scanned_pdf())}
    url = f"/api/knowledge-bases/{office['kb']}/documents"
    document = api.client.post(url, files=files, headers=office["owner"]).json()
    api.run_worker()

    saved = api.client.get(f"/api/documents/{document['id']}", headers=office["owner"]).json()
    assert (saved["status"], saved["pageCount"]) == ("ready", 1), saved["errorMessage"]
    query = {"query": "nghỉ ngày 02 tháng 9"}
    hits = api.client.post(f"/api/orgs/{office['org']}/search", json=query, headers=office["owner"]).json()
    assert "Phòng Hành chính" in hits[0]["content"]
