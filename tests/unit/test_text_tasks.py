from __future__ import annotations

import re

import pytest

from cleantext_studio.intelligence.text_tasks import (
    TextTooLongError,
    split_text_for_context,
)


def test_long_prose_splits_at_boundaries_and_carries_heading_context() -> None:
    paragraph = "This sentence preserves its complete meaning and details. " * 45
    source = f"# Findings\n\n{paragraph}\n\n## Limitations\n\n{paragraph}"

    chunks = split_text_for_context(source, max_characters=800)

    assert len(chunks) >= 4
    assert all(len(chunk.text) <= 800 for chunk in chunks)
    assert chunks[0].heading_context == ("Findings",)
    assert any(chunk.heading_context == ("Findings", "Limitations") for chunk in chunks)
    normalized_source = re.sub(r"\s+", "", source)
    normalized_chunks = re.sub(r"\s+", "", "\n\n".join(chunk.text for chunk in chunks))
    assert normalized_chunks == normalized_source


def test_code_and_display_math_blocks_remain_whole() -> None:
    code = "```python\nvalue = 1\n" + "print(value)\n" * 10 + "```"
    math = "$$\nE = mc^2\n$$"
    source = f"Intro.\n\n{code}\n\n{math}\n\nConclusion."

    chunks = split_text_for_context(source, max_characters=500)
    combined = "\n\n".join(chunk.text for chunk in chunks)

    assert code in combined
    assert math in combined


@pytest.mark.parametrize(
    "block",
    [
        "```python\n" + "x = 1\n" * 100 + "```",
        "$$\n" + "x + y = z\n" * 100 + "$$",
    ],
)
def test_oversized_indivisible_blocks_fail_without_truncation(block: str) -> None:
    with pytest.raises(TextTooLongError, match="longer than the safe input limit"):
        split_text_for_context(block, max_characters=500)


def test_inline_code_math_links_and_paths_are_not_split_inside_tokens() -> None:
    source = (
        "Context " * 35
        + "keep `--preserve-paths=true` and $x_{i+1}$ plus "
        + "https://example.com/a/very/long/path "
        + r"E:\Projects\CleanText Studio\source.py "
        + "after this sentence. "
        + "More prose. " * 30
    )

    chunks = split_text_for_context(source, max_characters=600)
    combined = "\n\n".join(chunk.text for chunk in chunks)

    assert "`--preserve-paths=true`" in combined
    assert "$x_{i+1}$" in combined
    assert "https://example.com/a/very/long/path" in combined
    assert r"E:\Projects\CleanText Studio\source.py" in combined


def test_unclosed_code_block_reports_clear_error() -> None:
    with pytest.raises(TextTooLongError, match="unclosed code"):
        split_text_for_context("before\n\n```python\nprint('unfinished')")
