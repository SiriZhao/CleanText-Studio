"""Conservative multi-source table detection without flattening cell content."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

from bs4 import BeautifulSoup

from cleantext_studio.math.span_scanner import MathSpanScanner


class TableSourceType(StrEnum):
    MARKDOWN = "markdown"
    TSV = "tsv"
    ALIGNED = "aligned"
    HTML = "html"
    DOCX_NATIVE = "docx_native"


@dataclass(frozen=True, slots=True)
class TableRegion:
    start: int
    end: int
    source_type: TableSourceType
    confidence: float
    row_count: int
    column_count: int


class TableDetector:
    # Compact ``|-|-|`` separators are emitted by several Markdown tools.
    # Requiring a matching multi-column header keeps this conservative.
    _separator_cell = re.compile(r"^:?-+:?$")
    _aligned_gap = re.compile(r"\s{2,}")

    def detect(self, lines: list[str]) -> list[TableRegion]:
        output: list[TableRegion] = []
        index = 0
        while index < len(lines):
            region = self._markdown(lines, index) or self._html(lines, index) or self._regular(lines, index, "\t", TableSourceType.TSV) or self._aligned(lines, index)
            if region is None:
                index += 1
            else:
                output.append(region)
                index = region.end
        return output

    def _markdown(self, lines: list[str], index: int) -> TableRegion | None:
        if index + 1 >= len(lines):
            return None
        header = self.split_pipe_row(lines[index])
        separator = self.split_pipe_row(lines[index + 1])
        if len(header) < 2 or len(separator) != len(header):
            return None
        if not all(self._separator_cell.fullmatch(cell.replace(" ", "")) for cell in separator):
            return None
        end = index + 2
        while end < len(lines) and lines[end].strip() and len(self.split_pipe_row(lines[end])) == len(header):
            end += 1
        return TableRegion(index, end, TableSourceType.MARKDOWN, 1.0, end - index, len(header))

    def _regular(self, lines: list[str], index: int, delimiter: str, kind: TableSourceType) -> TableRegion | None:
        if delimiter not in lines[index]:
            return None
        columns = len(lines[index].split(delimiter))
        end = index
        while end < len(lines) and lines[end].strip() and len(lines[end].split(delimiter)) == columns:
            end += 1
        return TableRegion(index, end, kind, 0.98, end - index, columns) if columns >= 2 and end - index >= 2 else None

    def _aligned(self, lines: list[str], index: int) -> TableRegion | None:
        cells = self._aligned_gap.split(lines[index].strip())
        if len(cells) < 2:
            return None
        end = index
        while end < len(lines):
            row = self._aligned_gap.split(lines[end].strip())
            if not lines[end].strip() or len(row) != len(cells):
                break
            end += 1
        rows = [self._aligned_gap.split(line.strip()) for line in lines[index:end]]
        if end - index < 3 or any(any(len(cell) > 48 for cell in row) for row in rows):
            return None
        return TableRegion(index, end, TableSourceType.ALIGNED, 0.82, end - index, len(cells))

    def _html(self, lines: list[str], index: int) -> TableRegion | None:
        if "<table" not in lines[index].casefold():
            return None
        end = index
        while end < len(lines) and "</table>" not in lines[end].casefold():
            end += 1
        if end >= len(lines):
            return None
        end += 1
        soup = BeautifulSoup("\n".join(lines[index:end]), "html.parser")
        rows = soup.find_all("tr")
        columns = max((len(row.find_all(["th", "td"], recursive=False)) for row in rows), default=0)
        return TableRegion(index, end, TableSourceType.HTML, 1.0, len(rows), columns) if rows and columns >= 2 else None

    @staticmethod
    def split_pipe_row(line: str) -> list[str]:
        value = line.strip().replace("｜", "|")
        if "|" not in value:
            return [value]
        if value.startswith("|"):
            value = value[1:]
        if value.endswith("|") and not value.endswith(r"\|"):
            value = value[:-1]
        ranges = iter(MathSpanScanner().ranges(value))
        math = next(ranges, None)
        cells: list[str] = []
        current: list[str] = []
        index = 0
        while index < len(value):
            if value.startswith(r"\|", index):
                current.append("|")
                index += 2
                continue
            while math is not None and index >= math[1]:
                math = next(ranges, None)
            if value[index] == "|" and (math is None or index < math[0]):
                cells.append("".join(current).strip())
                current = []
            else:
                current.append(value[index])
            index += 1
        cells.append("".join(current).strip())
        return cells
