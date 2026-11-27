from pathlib import Path

import pytest

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import NodeType

ROOT = Path("tests/fixtures/multilingual")
EXPECTED_JOIN = {
    "zh_CN": "这是一个测试段落。",
    "zh_TW": "這是一個測試段落。",
    "en_US": "This is an important example paragraph.",
    "ja_JP": "これは重要なテスト段落です。",
    "ko_KR": "이것은 중요한 테스트 문단입니다.",
    "es_ES": "Esta es información útil para el documento.",
    "fr_FR": "C'est une information utile pour le document.",
    "de_DE": "Dies ist ein wichtiger Beispielabsatz.",
    "pt_BR": "Esta é uma informação útil para o documento.",
    "ru_RU": "Это очень важный пример для документа.",
    "ar": "هذا نص طويل ومفيد؟",
    "hi_IN": "यह एक महत्वपूर्ण परीक्षण है।",
}


@pytest.mark.parametrize("locale", EXPECTED_JOIN)
def test_multilingual_fixture_preserves_script_structure_and_math(locale: str) -> None:
    source = (ROOT / f"{locale}.txt").read_text(encoding="utf-8")
    first = clean_text(source)
    second = clean_text(first.text)

    assert EXPECTED_JOIN[locale] in first.text
    assert first.text == second.text
    assert "https://example.com/" in first.text
    assert "$x^2+y^2=z^2$" in first.text
    assert first.document_tree is not None
    assert sum(node.node_type == NodeType.TABLE for node in first.document_tree.children) == 1
    assert first.stats.formulas_detected == 2
