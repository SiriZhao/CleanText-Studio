from __future__ import annotations

import pytest

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.normalizer import SafeUnicodeNormalizer
from cleantext_studio.models import CleanOptions, ParagraphBreakMode


@pytest.mark.parametrize(
    "sample",
    [
        "ℝ ℂ ℤ 𝑥 𝐀 x² a₁ Ⅳ ∑ √ ∞ ∫ π × ≤ ≥",
        "café déjà vu información útil",
        "اَلْعَرَبِيَّةُ ١٢٣ ؟ ؛",
        "यह एक परीक्षण है।",
        "中文，繁體中文、日本語。한국어.",
    ],
)
def test_safe_normalization_preserves_semantic_unicode(sample: str) -> None:
    assert SafeUnicodeNormalizer().normalize(sample) == sample


def test_protected_regions_are_byte_for_byte_stable() -> None:
    source = "公式 $𝑥² ∈ ℝ$，代码 `ℤ = {0, 1}`，网址 https://example.com/Ａ?q=Ⅳ"
    normalized = SafeUnicodeNormalizer().normalize(source)
    assert "$𝑥² ∈ ℝ$" in normalized
    assert "`ℤ = {0, 1}`" in normalized
    assert "https://example.com/Ａ?q=Ⅳ" in normalized


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("这是一个\n测试。", "这是一个测试。"),
        ("This is an important\nexample.", "This is an important example."),
        ("Это очень важный\nпример.", "Это очень важный пример."),
        ("هذا نص\nطويل", "هذا نص طويل"),
        ("यह एक\nपरीक्षण।", "यह एक परीक्षण।"),
        ("información\nútil", "información útil"),
    ],
)
def test_multiscript_wrapped_line_joining(source: str, expected: str) -> None:
    result = clean_text(
        source,
        CleanOptions(paragraph_break_mode=ParagraphBreakMode.COMPACT),
    )
    assert result.text == expected


def test_cleaning_is_idempotent_for_multilingual_document() -> None:
    source = "## Глава 2\n\nЭто очень важный\nпример с формулой $𝑥² ∈ ℝ$."
    first = clean_text(source).text
    assert clean_text(first).text == first


def test_cleaner_does_not_inject_chinese_presentation_copy() -> None:
    result = clean_text("Architecture ![diagram](architecture.png)")
    assert "图片" not in result.text
    assert "Architecture" in result.text
    assert "diagram" in result.text
