from __future__ import annotations

import time

from cleantext_studio.cleaners import clean_text


def test_large_structured_document_has_bounded_cleaning_time() -> None:
    paragraphs = [f"Paragraph {index} with some ordinary text." for index in range(1000)]
    table = [
        "| A | B | C | D | E | F | G |",
        "| - | - | - | - | - | - | - |",
        *[
            f"| {row} | {row}a | text | value | 1 | $x_{row}$ | note |"
            for row in range(60)
        ],
    ]
    formulas = [f"$$\\frac{{a_{index}}}{{b_{index}}}$$" for index in range(80)]
    source = "\n".join([*paragraphs, *table, *formulas])
    started = time.perf_counter()
    result = clean_text(source)
    elapsed = time.perf_counter() - started
    assert result.structure_report["table"] == 1
    assert result.structure_report["inline_math"] >= 60
    assert elapsed < 30
