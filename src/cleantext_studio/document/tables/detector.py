"""Conservative multi-source table detection without flattening cell content."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from enum import StrEnum

from bs4 import BeautifulSoup

from .native import scan_tables, split_pipe_row


class TableSourceType(StrEnum):
    MARKDOWN = "markdown"
    TSV = "tsv"
    CSV = "csv"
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

    rows: list[list[str]] | None = None
    recovered: bool = False


class TableDetector:
    split_pipe_row = staticmethod(split_pipe_row)

    def detect(self, lines: list[str]) -> list[TableRegion]:
        text = "\n".join(lines)
        output = []
        for item in scan_tables(text):
            kind = TableSourceType(item["kind"])
            confidence = {"markdown": 1.0, "aligned": 0.82, "tsv": 0.98}[kind]
            rows = item["rows"]
            output.append(
                TableRegion(
                    item["start"],
                    item["end"],
                    kind,
                    0.86 if item["recovered"] else confidence,
                    len(rows),
                    len(rows[0]),
                    rows,
                    item["recovered"],
                )
            )
        if "<table" not in text.lower() and text.count(",") < 3:
            return output
        native = {r.start: r for r in output}
        output = []
        index = 0
        fence = ""
        while index < len(lines):
            line = lines[index].strip()
            if fence:
                if line.startswith(fence) and not line.strip(fence[0]):
                    fence = ""
                index += 1
                continue
            if match := re.match(r"^(`{3,}|~{3,})", line):
                fence = match[1]
                index += 1
                continue
            region = self._html(lines, index) or native.get(index)
            if region is None and "," in line:
                region = self._csv(lines, index, native)
            if region is not None:
                output.append(region)
                index = region.end
            else:
                index += 1
        return output

    @staticmethod
    def _csv(lines: list[str], start: int, native: dict[int, TableRegion]) -> TableRegion | None:
        if start and "," in lines[start - 1]:
            return None
        end = start
        while end < len(lines) and "," in lines[end] and end not in native:
            end += 1
        if end - start < 3:
            return None
        try:
            rows = list(csv.reader(lines[start:end], strict=True, skipinitialspace=True))
        except csv.Error:
            return None
        width = len(rows[0])
        if not 2 <= width <= 1024 or width * len(rows) > 250_000:
            return None
        if len(rows) != end - start or any(len(r) != width for r in rows):
            return None
        # A header and a stable numeric field distinguish a pasted grid from prose.
        if not all(c.strip() and len(c) <= 48 and not c.isnumeric() for c in rows[0]):
            return None
        if not any(
            all(re.fullmatch(r"[+-]?\d+(?:\.\d+)?", row[i].strip()) for row in rows[1:])
            for i in range(width)
        ):
            return None
        return TableRegion(start, end, TableSourceType.CSV, 0.9, len(rows), width, rows)

    def _html(self, lines: list[str], index: int) -> TableRegion | None:
        if "<table" not in lines[index].casefold():
            return None
        end = index
        while end < len(lines) and end - index < 10000 and "</table>" not in lines[end].casefold():
            end += 1
        if end >= len(lines) or "</table>" not in lines[end].casefold():
            return None
        end += 1
        soup = BeautifulSoup("\n".join(lines[index:end]), "html.parser")
        rows = soup.find_all("tr")
        columns = max((len(row.find_all(["th", "td"], recursive=False)) for row in rows), default=0)
        return (
            TableRegion(index, end, TableSourceType.HTML, 1.0, len(rows), columns)
            if rows and columns >= 2
            else None
        )
