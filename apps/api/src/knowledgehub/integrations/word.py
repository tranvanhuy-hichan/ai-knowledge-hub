"""Turns the editor's HTML into a Word file on an A4 page."""

import asyncio
import io
import re
from html.parser import HTMLParser

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Mm, Pt

# control characters are not allowed inside a Word file
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_ALIGN = {"center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}
_VOID = {"br", "hr", "img", "col", "input", "meta"}
_MARKS = {"strong": "bold", "b": "bold", "em": "italic", "i": "italic", "u": "underline", "s": "strike"}
_HEADING_SIZES = {"h1": 16, "h2": 14, "h3": 13}
_TEXT_WIDTH_MM = 165


class _Node:
    def __init__(self, tag: str, attrs: dict) -> None:
        self.tag = tag
        self.attrs = attrs
        self.children: list = []

    def find_all(self, tag: str) -> list:
        found = []
        for child in self.children:
            if isinstance(child, _Node):
                found += [child] if child.tag == tag else child.find_all(tag)
        return found


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.root = _Node("root", {})
        self._open = [self.root]

    def handle_starttag(self, tag: str, attrs: list) -> None:
        node = _Node(tag, {name: value or "" for name, value in attrs})
        self._open[-1].children.append(node)
        if tag not in _VOID:
            self._open.append(node)

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self._open) - 1, 0, -1):
            if self._open[index].tag == tag:
                del self._open[index:]
                return

    def handle_data(self, data: str) -> None:
        self._open[-1].children.append(data)


class DocxWriter:
    async def write(self, content: str) -> bytes:
        return await asyncio.to_thread(self._write, content)

    def _write(self, content: str) -> bytes:
        builder = _TreeBuilder()
        builder.feed(_CONTROL.sub("", content))
        builder.close()
        document = _new_document()
        _add_blocks(document, builder.root)
        buffer = io.BytesIO()
        document.save(buffer)
        return buffer.getvalue()


def _new_document():
    document = Document()
    page = document.sections[0]
    page.page_width, page.page_height = Mm(210), Mm(297)
    page.top_margin, page.bottom_margin = Mm(20), Mm(20)
    page.left_margin, page.right_margin = Mm(30), Mm(15)
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style.paragraph_format.space_after = Pt(4)
    return document


def _add_blocks(container, node: _Node, first=None) -> None:
    """`first` is the empty paragraph a new table cell already has."""
    spare = [first] if first is not None else []

    def paragraph(style: str | None = None):
        if spare:
            return spare.pop()
        return container.add_paragraph(style=style)

    for child in node.children:
        if isinstance(child, str):
            if child.strip():
                paragraph().add_run(child.strip())
        elif child.tag == "p" or child.tag in _HEADING_SIZES:
            _fill(paragraph(), child)
        elif child.tag in ("ul", "ol"):
            _add_list(paragraph, child, 0)
        elif child.tag == "table":
            _add_table(container, child)
            spare.clear()
        elif child.tag == "hr":
            line = paragraph()
            line.alignment = WD_ALIGN_PARAGRAPH.CENTER
            line.add_run("―――――――")
        else:
            _add_blocks(container, child)


def _fill(paragraph, node: _Node) -> None:
    align = re.search(r"text-align:\s*(\w+)", node.attrs.get("style", ""))
    if align and align.group(1) in _ALIGN:
        paragraph.alignment = _ALIGN[align.group(1)]
    base = {"bold": True, "size": _HEADING_SIZES[node.tag]} if node.tag in _HEADING_SIZES else {}
    _add_runs(paragraph, node, base)


def _add_runs(paragraph, node: _Node, marks: dict) -> None:
    for child in node.children:
        if isinstance(child, str):
            run = paragraph.add_run(child)
            run.bold = marks.get("bold")
            run.italic = marks.get("italic")
            run.underline = marks.get("underline")
            run.font.strike = marks.get("strike")
            if "size" in marks:
                run.font.size = Pt(marks["size"])
        elif child.tag == "br":
            paragraph.add_run().add_break()
        elif child.tag in _MARKS:
            _add_runs(paragraph, child, {**marks, _MARKS[child.tag]: True})
        else:
            _add_runs(paragraph, child, marks)


def _add_list(paragraph, node: _Node, depth: int) -> None:
    """Numbers are written as text so that every list starts again from 1."""
    items = [child for child in node.children if isinstance(child, _Node) and child.tag == "li"]
    for number, item in enumerate(items, start=1):
        marker = f"{number}. " if node.tag == "ol" else "• "
        for child in item.children:
            if not isinstance(child, _Node):
                continue
            if child.tag in ("ul", "ol"):
                _add_list(paragraph, child, depth + 1)
                continue
            line = paragraph()
            line.paragraph_format.left_indent = Mm(10 + 8 * depth)
            line.paragraph_format.first_line_indent = Mm(-5)
            line.add_run(marker)
            _fill(line, child)
            marker = ""


def _add_table(container, node: _Node) -> None:
    rows = [[c for c in row.children if isinstance(c, _Node) and c.tag in ("td", "th")] for row in node.find_all("tr")]
    columns = max((sum(_span(cell) for cell in row) for row in rows), default=0)
    if columns == 0:
        return
    # a cell's container has no width of its own, the document does not need one
    table = container.add_table(rows=len(rows), cols=columns)
    if node.attrs.get("data-borderless") != "true":
        table.style = "Table Grid"
    widths = _column_widths(rows, columns)
    table.autofit = False
    # Word reads the width of each cell, other programs read the width of the column
    for column, width in zip(table.columns, widths, strict=True):
        column.width = Mm(width)
    for row_index, row in enumerate(rows):
        column = 0
        for cell_node in row:
            if column >= columns:
                break
            last = min(column + _span(cell_node), columns) - 1
            cell = table.cell(row_index, column)
            if last > column:
                cell = cell.merge(table.cell(row_index, last))
            cell.width = Mm(sum(widths[column:last + 1]))
            _add_blocks(cell, cell_node, cell.paragraphs[0])
            if node.attrs.get("data-borderless") == "true":
                _shrink(cell)
            column = last + 1


def _shrink(cell) -> None:
    """Header and signature blocks are set one size smaller, so the national title fits one line."""
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(12)


def _span(cell: _Node) -> int:
    value = cell.attrs.get("colspan", "1")
    return min(int(value), 20) if value.isdigit() and int(value) > 0 else 1


def _column_widths(rows: list, columns: int) -> list[float]:
    """Shares the page width the way the editor's columns were dragged."""
    pixels = []
    for cell in rows[0]:
        given = cell.attrs.get("colwidth", "").split(",")
        pixels += [int(item) if item.isdigit() else 0 for item in given][: _span(cell)]
    if len(pixels) != columns or not all(pixels):
        return [_TEXT_WIDTH_MM / columns] * columns
    return [_TEXT_WIDTH_MM * value / sum(pixels) for value in pixels]
