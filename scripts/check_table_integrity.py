from __future__ import annotations

import json
import re
from pathlib import Path

from cleantext_studio.cleaners import clean_text
from cleantext_studio.cleaners.tables import SEPARATOR_CELL, split_row


def source_table_shapes(source: str) -> list[tuple[int, int]]:
    lines = source.splitlines()
    shapes: list[tuple[int, int]] = []
    index = 0
    while index + 1 < len(lines):
        header = split_row(lines[index])
        separator = split_row(lines[index + 1])
        if (
            len(header) >= 2
            and len(separator) == len(header)
            and all(SEPARATOR_CELL.fullmatch(cell.replace(" ", "")) for cell in separator)
        ):
            rows = 0
            cursor = index + 2
            while cursor < len(lines) and "|" in lines[cursor] and lines[cursor].strip():
                rows += 1
                cursor += 1
            shapes.append((rows, len(header)))
            index = cursor
            continue
        index += 1
    return shapes


def main() -> int:
    fixture = Path("tests/fixtures/v1.6.0/complex_multilingual_document.md")
    source = fixture.read_text(encoding="utf-8")
    expected = source_table_shapes(source)
    result = clean_text(source)
    tables = [block.table for block in result.blocks if block.table is not None]
    actual = [(len(table.rows), table.column_count) for table in tables]
    table_formulae = sum(
        run.math is not None
        for table in tables
        for row in table.cell_rows
        for cell in row
        for run in cell.runs
    )
    report = {
        "tables": len(tables),
        "source_shapes": expected,
        "parsed_shapes": actual,
        "data_rows": sum(rows for rows, _columns in actual),
        "columns": [columns for _rows, columns in actual],
        "cells": sum((rows + 1) * columns for rows, columns in actual),
        "table_formulae": table_formulae,
        "lost_rows": sum(rows for rows, _ in expected) - sum(rows for rows, _ in actual),
        "lost_columns": sum(columns for _, columns in expected)
        - sum(columns for _, columns in actual),
        # Text mode intentionally preserves user-readable source.  Preview and
        # DOCX residue are enforced separately by the parity and package gates.
        "text_mode_latex_source_runs": len(
            re.findall(r"\\(?:frac|sqrt|text|mathbf|mathcal)\b", result.text)
        ),
    }
    assert expected == actual
    assert report["lost_rows"] == 0
    assert report["lost_columns"] == 0
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
