import html
import re

import emoji
from bs4 import BeautifulSoup

from cleantext_studio.document.tables import TableDetector, TableSourceType
from cleantext_studio.math.protector import MathProtector, ProtectedMath
from cleantext_studio.models import (
    InlineRun,
    InlineRunType,
    LinkMode,
    ListMode,
    TableCellData,
    TableCellType,
    TableData,
    TextBlock,
    TextBlockType,
)

from .markdown_cleaner import MarkdownCleaner

SEPARATOR_CELL = re.compile(r"^:?-+:?$")


def split_row(line: str) -> list[str]:
    return TableDetector.split_pipe_row(line)


class TableCellCleaningPipeline:
    """Clean inline presentation syntax without flattening math expressions."""

    def __init__(self) -> None:
        self.markdown = MarkdownCleaner()
        self.math = MathProtector()

    def clean(self, value: str) -> str:
        return self.clean_cell(value).text

    def clean_cell(self, value: str) -> TableCellData:
        raw_source = value
        value = html.unescape(value)
        line_break = "CTSTABLEEXPLICITBREAKTOKEN"
        value = re.sub(r"<br\s*/?>", line_break, value, flags=re.IGNORECASE)
        if re.search(r"</?[A-Za-z][^>]*>", value):
            value = BeautifulSoup(value, "html.parser").get_text(" ")
        protected, formulas = self.math.protect_inline(value)
        cleaned = self.markdown.clean(
            protected,
            link_mode=LinkMode.TEXT_ONLY,
            list_mode=ListMode.KEEP,
        ).text
        cleaned = emoji.replace_emoji(cleaned, replace="")
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        cleaned = re.sub(r"\s*\n\s*", " ", cleaned).strip()
        cleaned = cleaned.replace(line_break, "\n")
        cleaned = self.math.restore(cleaned, formulas)
        return TableCellData(
            raw_source,
            cleaned,
            self._cell_type(cleaned, formulas),
            self._runs(cleaned, formulas),
        )

    @staticmethod
    def _cell_type(value: str, formulas: list[ProtectedMath]) -> TableCellType:
        if "\n" in value:
            return TableCellType.MULTILINE
        if formulas:
            return TableCellType.INLINE_MATH
        if re.search(r"https?://", value):
            return TableCellType.LINK
        return TableCellType.TEXT

    @staticmethod
    def _runs(value: str, formulas: list[ProtectedMath]) -> list[InlineRun]:
        runs: list[InlineRun] = []
        cursor = 0
        for protected in formulas:
            source = protected.data.source_text
            index = value.find(source, cursor)
            if index < 0:
                continue
            if index > cursor:
                runs.append(InlineRun(InlineRunType.TEXT, value[cursor:index]))
            runs.append(InlineRun(InlineRunType.INLINE_MATH, source, protected.data))
            cursor = index + len(source)
        if cursor < len(value):
            runs.append(InlineRun(InlineRunType.TEXT, value[cursor:]))
        return runs or [InlineRun(InlineRunType.TEXT, value)]


class TablePostProcessor:
    """Remove presentation residue and columns made empty by configured cleanup."""

    _decorative_headers = {"", "emoji", "图标", "符号", "icon"}

    def process(self, data: TableData) -> int:
        removable: list[int] = []
        for column, header in enumerate(data.headers):
            values = [row[column].strip() for row in data.rows]
            if header.strip().casefold() in self._decorative_headers and not any(values):
                removable.append(column)
        for column in reversed(removable):
            del data.headers[column]
            del data.alignments[column]
            if column < len(data.header_cells):
                del data.header_cells[column]
            for row_values in data.rows:
                del row_values[column]
            for structured_row in data.cell_rows:
                del structured_row[column]
        return len(removable)


class TableWidthPlanner:
    """Allocate more page width to descriptive columns than category columns."""

    def proportions(self, data: TableData) -> list[float]:
        if not data.headers:
            return []
        scores: list[float] = []
        for column, header in enumerate(data.headers):
            values = [header, *(row[column] for row in data.rows)]
            average = sum(len(value.replace("\n", "")) for value in values) / len(values)
            numeric = sum(value.replace(".", "").isdigit() for value in values) / len(values)
            score = max(8.0, min(44.0, average))
            if numeric > 0.7:
                score *= 0.7
            scores.append(score)
        total = sum(scores)
        return [score / total for score in scores]


def parse_table(lines: list[str], source_type: str | None = None) -> TableData | None:
    """Parse a high-confidence detected table without changing cell ownership."""
    if len(lines) < 2:
        return None
    kind = source_type or _infer_source_type(lines)
    if kind == TableSourceType.HTML.value:
        return _parse_html_table(lines)
    if kind in {TableSourceType.TSV.value, TableSourceType.ALIGNED.value}:
        return _parse_delimited_table(lines, kind)
    cleaner = TableCellCleaningPipeline()
    header_cells = [cleaner.clean_cell(cell) for cell in split_row(lines[0])]
    header = [cell.text for cell in header_cells]
    separator = split_row(lines[1])
    if (
        len(header) < 2
        or len(separator) != len(header)
        or not all(SEPARATOR_CELL.fullmatch(cell.replace(" ", "")) for cell in separator)
    ):
        return None
    alignments = [
        (
            "center"
            if cell.startswith(":") and cell.endswith(":")
            else "right"
            if cell.endswith(":")
            else "left"
        )
        for cell in separator
    ]
    rows: list[list[str]] = []
    cell_rows: list[list[TableCellData]] = []
    malformed_rows: list[int] = []
    for row_number, line in enumerate(lines[2:], 3):
        cells = [cleaner.clean_cell(cell) for cell in split_row(line)]
        if len(cells) != len(header):
            malformed_rows.append(row_number)
        cells = (cells + [TableCellData("", "")] * len(header))[: len(header)]
        cell_rows.append(cells)
        rows.append([cell.text for cell in cells])
    data = TableData(
        header,
        rows,
        alignments,
        "\n".join(lines),
        malformed_rows,
        header_cells=header_cells,
        cell_rows=cell_rows,
        source_type=TableSourceType.MARKDOWN.value,
        confidence=1.0,
    )
    removed = TablePostProcessor().process(data)
    if removed:
        data.malformed_rows.append(-removed)
    return data


def _infer_source_type(lines: list[str]) -> str:
    if lines and "<table" in lines[0].casefold():
        return TableSourceType.HTML.value
    if lines and "\t" in lines[0]:
        return TableSourceType.TSV.value
    if lines and "|" not in lines[0] and "｜" not in lines[0]:
        return TableSourceType.ALIGNED.value
    return TableSourceType.MARKDOWN.value


def _parse_delimited_table(lines: list[str], source_type: str) -> TableData | None:
    splitter = (lambda value: value.split("\t")) if source_type == TableSourceType.TSV.value else (lambda value: re.split(r"\s{2,}", value.strip()))
    rows = [[cell.strip() for cell in splitter(line)] for line in lines if line.strip()]
    if len(rows) < 2 or len(rows[0]) < 2 or any(len(row) != len(rows[0]) for row in rows):
        return None
    cleaner = TableCellCleaningPipeline()
    header_cells = [cleaner.clean_cell(cell) for cell in rows[0]]
    cell_rows = [[cleaner.clean_cell(cell) for cell in row] for row in rows[1:]]
    confidence = 0.98 if source_type == TableSourceType.TSV.value else 0.82
    return TableData(
        [cell.text for cell in header_cells],
        [[cell.text for cell in row] for row in cell_rows],
        ["left"] * len(header_cells),
        "\n".join(lines),
        header_cells=header_cells,
        cell_rows=cell_rows,
        source_type=source_type,
        confidence=confidence,
    )


def _parse_html_table(lines: list[str]) -> TableData | None:
    soup = BeautifulSoup("\n".join(lines), "html.parser")
    row_tags = soup.find_all("tr")
    raw_rows = [
        [cell.get_text("\n", strip=True) for cell in row.find_all(["th", "td"], recursive=False)]
        for row in row_tags
    ]
    if not raw_rows or len(raw_rows[0]) < 2:
        return None
    width = len(raw_rows[0])
    if any(len(row) != width for row in raw_rows):
        return None
    cleaner = TableCellCleaningPipeline()
    header_cells = [cleaner.clean_cell(cell) for cell in raw_rows[0]]
    cell_rows = [[cleaner.clean_cell(cell) for cell in row] for row in raw_rows[1:]]
    return TableData(
        [cell.text for cell in header_cells],
        [[cell.text for cell in row] for row in cell_rows],
        ["left"] * width,
        "\n".join(lines),
        header_cells=header_cells,
        cell_rows=cell_rows,
        source_type=TableSourceType.HTML.value,
        confidence=1.0,
    )


def consolidate_table_blocks(blocks: list[TextBlock]) -> list[TextBlock]:
    output: list[TextBlock] = []
    index = 0
    while index < len(blocks):
        if blocks[index].type != TextBlockType.TABLE:
            output.append(blocks[index])
            index += 1
            continue
        end = index
        while end < len(blocks) and blocks[end].type == TextBlockType.TABLE:
            end += 1
        group = blocks[index:end]
        source_type = str(group[0].metadata.get("table_source_type", "markdown"))
        data = parse_table([block.text for block in group], source_type)
        if data:
            first = group[0]
            first.text = data.source
            first.table = data
            first.modified = any(b.modified for b in group)
            output.append(first)
        else:
            output.extend(group)
        index = end
    return output
