from __future__ import annotations

import pytest

from cleantext_studio.document.tables.detector import TableDetector, TableSourceType


@pytest.mark.parametrize(
    ("source", "kind", "shape"),
    [
        ("| A | B |\n| --- | --- |\n| 1 | 2 |", TableSourceType.MARKDOWN, (3, 2)),
        ("A | B\n--- | ---\n1 | 2", TableSourceType.MARKDOWN, (3, 2)),
        ("A｜B\n---｜---\n1｜2", TableSourceType.MARKDOWN, (3, 2)),
        ("A\tB\n1\t2\n3\t4", TableSourceType.TSV, (3, 2)),
        ("Name    Score\nAlice   10\nBob     12", TableSourceType.ALIGNED, (3, 2)),
    ],
)
def test_table_detector_recognizes_structural_sources(
    source: str, kind: TableSourceType, shape: tuple[int, int]
) -> None:
    regions = TableDetector().detect(source.splitlines())
    assert len(regions) == 1
    assert regions[0].source_type == kind
    assert (regions[0].row_count, regions[0].column_count) == shape
    assert regions[0].confidence >= 0.8


@pytest.mark.parametrize(
    "source",
    [
        "This sentence contains a | pipe but is not a table.",
        "x | y",
        "A  short phrase\nAnother unrelated line",
        "$P(A | B)$ is conditional probability.",
    ],
)
def test_table_detector_is_conservative(source: str) -> None:
    assert TableDetector().detect(source.splitlines()) == []


def test_math_and_escaped_pipes_do_not_split_cells() -> None:
    source = "| Label | Value |\n| --- | --- |\n| escaped \\| pipe | $P(A \\mid B)$ |"
    region = TableDetector().detect(source.splitlines())[0]
    assert region.column_count == 2
