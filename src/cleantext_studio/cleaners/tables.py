import html
import re
from typing import Any

import emoji
from bs4 import BeautifulSoup

from cleantext_studio.document.tables import TableDetector, TableRegion, TableSourceType
from cleantext_studio.math.protector import MathProtector, ProtectedMath
from cleantext_studio.models import (
    InlineRun,
    InlineRunType,
    LinkMode,
    ListMode,
    TableCellData,
    TableCellType,
    TableData,
)

from .markdown_cleaner import InlineLiterals, MarkdownCleaner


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
        # Plain cells dominate typical sheets. No parser or regex work is
        # required for literal ASCII identifiers and numbers.
        if value.isascii() and value.replace(" ", "").isalnum() and "  " not in value:
            return TableCellData(
                value,
                value.strip(),
                TableCellType.TEXT,
                [InlineRun(InlineRunType.TEXT, value.strip())],
            )
        literal = InlineLiterals(value)
        value = html.unescape(literal.mask(value))
        line_break = "CTSTABLEEXPLICITBREAKTOKEN"
        while line_break in value:
            line_break += "X"
        value = re.sub(r"<br\s*/?>", line_break, value, flags=re.IGNORECASE)
        if re.search(r"</?(?:b|i|em|span|div|strong|code|a|p|sup|sub|u)\b[^>]*>", value, re.I):
            value = BeautifulSoup(value, "html.parser").get_text(" ")
        protected, formulas = self.math.protect_inline(value)
        cleaned = self.markdown.clean(
            protected,
            link_mode=LinkMode.TEXT_ONLY,
            list_mode=ListMode.KEEP,
        ).text
        if not cleaned.isascii():
            cleaned = emoji.replace_emoji(cleaned, replace="")
        cleaned = re.sub(r"[ \t]+", " ", cleaned)
        cleaned = re.sub(r"\s*\n\s*", " ", cleaned).strip()
        cleaned = cleaned.replace(line_break, "\n")
        cleaned = literal.restore(self.math.restore(cleaned, formulas))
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

    _decorative_headers = {"emoji", "图标", "符号", "icon"}

    def process(self, data: TableData) -> int:
        removable: list[int] = []
        for column, header in enumerate(data.headers):
            if any(
                cell.col_span > 1 or cell.row_span > 1
                for cell in [
                    *data.header_cells,
                    *(row[column] for row in data.cell_rows if column < len(row)),
                ]
            ):
                continue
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


def parse_table(
    lines: list[str],
    source_type: str | None = None,
    *,
    region: TableRegion | None = None,
    cleaner: TableCellCleaningPipeline | None = None,
) -> TableData | None:
    """Materialize one detected region. Never truncate an over-wide row."""
    if not lines:
        return None
    if source_type == TableSourceType.HTML or "<table" in lines[0].casefold():
        return _parse_html_table(lines)
    if region is None:
        regions = TableDetector().detect(lines)
        if len(regions) != 1 or regions[0].start or regions[0].end != len(lines):
            return None
        region = regions[0]
    if not region.rows:
        return None
    rows = region.rows
    cleaner = cleaner or TableCellCleaningPipeline()
    markdown = region.source_type == TableSourceType.MARKDOWN
    divider = markdown and not region.recovered
    width = max(map(len, rows))
    if width * len(rows) > 250_000:
        raise ValueError("Table grid exceeds 250000 cells.")
    alignments = ["left"] * width
    if divider:
        for column, cell in enumerate(rows[1]):
            if cell.endswith(":"):
                alignments[column] = "center" if cell.startswith(":") else "right"
    malformed = []

    def materialize(row: list[str]) -> list[TableCellData]:
        return [cleaner.clean_cell(cell) for cell in row] + [
            TableCellData("", "") for _ in range(width - len(row))
        ]

    headers = materialize(rows[0])
    start = 2 if divider else 1
    cells = []
    for index, values in enumerate(rows[start:], start + 1):
        if len(values) != len(rows[0]) or (divider and values == rows[1]):
            malformed.append(index)
        cells.append(materialize(values))
    if region.recovered:
        lines = [lines[0], "|" + "---|" * width, *lines[1:]]
    data = TableData(
        [cell.text for cell in headers],
        [[cell.text for cell in row] for row in cells],
        alignments,
        "\n".join(lines),
        malformed,
        header_cells=headers,
        cell_rows=cells,
        source_type=region.source_type.value,
        confidence=region.confidence,
    )
    if markdown and not malformed and (removed := TablePostProcessor().process(data)):
        data.malformed_rows.append(-removed)
    return data


def _parse_html_table(lines: list[str]) -> TableData | None:
    soup = BeautifulSoup("\n".join(lines), "html.parser")
    if len(soup.find_all("table", limit=2)) != 1:
        return None
    row_tags = soup.find_all("tr")
    raw_rows = [row.find_all(["th", "td"], recursive=False) for row in row_tags]
    if not raw_rows:
        return None
    cleaner = TableCellCleaningPipeline()
    grid = _build_html_grid(raw_rows, cleaner)
    if not grid or len(grid) < 2 or len(grid[0]) < 2:
        return None
    header_cells = grid[0]
    cell_rows = grid[1:]
    width = max(len(row) for row in grid)
    if any(len(row) != width for row in grid):
        return None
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


def _build_html_grid(
    raw_rows: list[list[Any]], cleaner: TableCellCleaningPipeline
) -> list[list[TableCellData]]:
    """Build a rectangular logical grid preserving rowspan/colspan ownership."""

    from dataclasses import replace

    occupied: dict[tuple[int, int], tuple[int, int]] = {}
    grid_rows: list[list[TableCellData]] = []
    max_width = 0

    for row_index, tags in enumerate(raw_rows):
        row: list[TableCellData] = []
        column = 0
        cell_index = 0
        while cell_index < len(tags):
            while (row_index, column) in occupied:
                origin = occupied[(row_index, column)]
                row.append(
                    TableCellData(
                        "",
                        "",
                        is_merge_anchor=False,
                        is_merge_continuation=True,
                        merge_origin=origin,
                        row_span=0,
                        col_span=0,
                        row=row_index,
                        column=column,
                    )
                )
                column += 1
            if cell_index >= len(tags):
                break
            tag = tags[cell_index]
            cell_index += 1
            row_span = max(1, int(tag.get("rowspan") or 1))
            col_span = max(1, int(tag.get("colspan") or 1))
            if (
                row_index + row_span > len(raw_rows)
                or column + col_span > 1024
                or (column + col_span) * len(raw_rows) > 250_000
            ):
                raise ValueError("HTML table span exceeds the logical grid limits.")
            cleaned = cleaner.clean_cell(str(tag.decode_contents()))
            cell = replace(
                cleaned,
                row=row_index,
                column=column,
                row_span=row_span,
                col_span=col_span,
                is_merge_anchor=True,
                is_merge_continuation=False,
                merge_origin=(row_index, column),
                header_role="header" if getattr(tag, "name", "") == "th" else "data",
            )
            row.append(cell)
            for rr in range(row_index, row_index + row_span):
                for cc in range(column, column + col_span):
                    if (rr, cc) in occupied:
                        raise ValueError("Overlapping HTML table spans.")
                    occupied[(rr, cc)] = (row_index, column)
            for cc in range(column + 1, column + col_span):
                row.append(
                    TableCellData(
                        "",
                        "",
                        is_merge_anchor=False,
                        is_merge_continuation=True,
                        merge_origin=(row_index, column),
                        row_span=0,
                        col_span=0,
                        row=row_index,
                        column=cc,
                    )
                )
            column += col_span
        max_width = max(max_width, column)
        grid_rows.append(row)

    for row_index, row in enumerate(grid_rows):
        while len(row) < max_width:
            column = len(row)
            origin_value = occupied.get((row_index, column))
            is_continuation = origin_value is not None
            if origin_value is None:
                origin_value = (0, 0)
            row.append(
                TableCellData(
                    "",
                    "",
                    is_merge_anchor=False,
                    is_merge_continuation=is_continuation,
                    merge_origin=origin_value,
                    row_span=0,
                    col_span=0,
                    row=row_index,
                    column=column,
                )
            )
    return grid_rows
