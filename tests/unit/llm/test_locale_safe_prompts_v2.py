from __future__ import annotations

import pytest

from cleantext_studio.llm.models import OptimizationMode
from cleantext_studio.llm.prompts import build_messages


@pytest.mark.parametrize(
    "text",
    [
        "Keep the original English language and facts.",
        "保持原文语言和事实。",
        "元の日本語と事実を保持します。",
        "Сохраните исходный язык и факты.",
        "احتفظ باللغة الأصلية والحقائق.",
    ],
)
def test_ai_prompt_requires_source_language_and_semantic_preservation(text: str) -> None:
    system, user = build_messages(text, OptimizationMode.LIGHT_CLEANUP)
    combined = system + user
    assert "Do not translate" in combined
    assert "preserve" in combined.casefold()
    assert text in user
    assert "<document_to_process>" in user
