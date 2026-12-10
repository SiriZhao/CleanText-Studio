from __future__ import annotations

from cleantext_studio.document.scripts import (
    Script,
    ScriptContext,
    classify_script,
    plural_category,
    script_counts,
)


def test_script_classifier_covers_supported_writing_systems() -> None:
    assert classify_script("汉") == Script.HAN
    assert classify_script("あ") == Script.HIRAGANA
    assert classify_script("カ") == Script.KATAKANA
    assert classify_script("한") == Script.HANGUL
    assert classify_script("é") == Script.LATIN
    assert classify_script("Ж") == Script.CYRILLIC
    assert classify_script("ع") == Script.ARABIC
    assert classify_script("ह") == Script.DEVANAGARI


def test_context_detects_rtl_and_mixed_scripts() -> None:
    context = ScriptContext.analyze("النص x_i(t) = 2")
    assert context.rtl_required
    assert Script.ARABIC in context.dominant_scripts
    assert context.mixed_script_ratio > 0


def test_incremental_script_context_matches_full_text_analysis() -> None:
    parts = ["עברית ", "العربية ", "English ", "Русский ", "हिन्दी ", "한글", "漢字"]
    accumulated = ""
    counts = script_counts("")

    for part in parts:
        accumulated += part
        counts.update(script_counts(part))
        assert ScriptContext.from_counts(counts) == ScriptContext.analyze(accumulated)


def test_cldr_style_plural_categories() -> None:
    assert plural_category("ru_RU", 1) == "one"
    assert plural_category("ru_RU", 2) == "few"
    assert plural_category("ru_RU", 5) == "many"
    assert plural_category("ar", 0) == "zero"
    assert plural_category("ar", 2) == "two"
    assert plural_category("ar", 7) == "few"
    assert plural_category("en_US", 2) == "other"
