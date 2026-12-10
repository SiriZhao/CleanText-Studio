from __future__ import annotations

from cleantext_studio.llm.base import LLMProvider
from cleantext_studio.llm.local_provider import (
    LocalLlamaProvider,
    _filter_reasoning_chunks,
)


def test_reasoning_filter_suppresses_split_think_blocks() -> None:
    chunks = (
        "Draft ",
        "<thi",
        "nk>private ",
        "reasoning</thi",
        "nk> final",
        " answer",
    )

    assert "".join(_filter_reasoning_chunks(chunks)) == "Draft  final answer"


def test_reasoning_filter_handles_multiple_blocks_and_empty_reasoning() -> None:
    chunks = ("<think></think>", "first", "<think>hidden</think>", " second")

    assert "".join(_filter_reasoning_chunks(chunks)) == "first second"


def test_reasoning_filter_preserves_plain_text_and_incomplete_opening_marker() -> None:
    assert "".join(_filter_reasoning_chunks(("plain ", "text"))) == "plain text"
    assert "".join(_filter_reasoning_chunks(("literal <", "thin"))) == "literal <thin"


def test_local_provider_implements_the_required_document_operation() -> None:
    assert LocalLlamaProvider.optimize_document is not LLMProvider.optimize_document
