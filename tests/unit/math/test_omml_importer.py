from __future__ import annotations

import pytest
from docx.oxml import OxmlElement

from cleantext_studio.math import (
    FormulaParser,
    OMMLConverter,
    OMMLImporter,
    UnicodeFormulaRenderer,
)


@pytest.mark.parametrize(
    "source",
    [
        r"\frac{a}{b}",
        "x^2",
        "x_1",
        r"\sqrt{x}",
        r"\sum_{i=1}^{N} x_i",
        r"\lim_{n\to\infty} f_n(x)",
        r"\begin{pmatrix}1 & 2 \\ 3 & 4\end{pmatrix}",
        r"\begin{cases}a & b \\ c & d\end{cases}",
        r"\hat{x}+\bar{y}",
        r"\left(a+b\right)",
        r"\prod_{k=1}^{m} p_k",
    ],
)
def test_omml_roundtrip_preserves_formula_semantics(source: str) -> None:
    ast = FormulaParser().parse(source)
    converted = OMMLConverter().convert_ast(ast, display=False, fallback_source=source)
    assert converted.converted and converted.element is not None
    imported = OMMLImporter().import_element(converted.element)
    assert imported.ast is not None
    assert not imported.unsupported
    assert UnicodeFormulaRenderer().render(imported.ast) == UnicodeFormulaRenderer().render(ast)


def test_unsupported_omml_is_kept_visible_and_reported() -> None:
    element = OxmlElement("m:oMath")
    element.append(OxmlElement("m:phant"))
    result = OMMLImporter().import_element(element)
    assert result.ast is None
    assert result.unsupported
    assert result.warnings
    assert "<m:oMath" in result.fallback_text
