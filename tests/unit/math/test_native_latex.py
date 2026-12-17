from __future__ import annotations

import pytest
from docx.oxml.ns import qn

from cleantext_studio.math import OMMLConverter, OMMLImporter, UnicodeFormulaRenderer
from cleantext_studio.math.ast import FormulaNode, Group, Root, Text
from cleantext_studio.math.latex import to_latex


@pytest.mark.parametrize(("source", "expected"), [
    (r"\frac{x_i^2}{\sqrt[3]{1+x_i}}", r"\frac{x_{i}^{2}}{\sqrt[3]{1+x_{i}}}"),
    (r"\sum_{i=1}^{N}x_i", r"\sum_{i=1}^{N}{x_{i}}"),
    (r"\int_0^1\frac{1}{x}dx", r"\int_{0}^{1}{\frac{1}{x}dx}"),
    (r"\lim_{x\to 0}^{k}\frac{\sin x}{x}", r"\lim_{x→0}^{k}{\frac{\sin x}{x}}"),
    (r"\left.\frac{x_1}{y^2}\right|", r"\left.\frac{x_{1}}{y^{2}}\right|"),
    (r"\mathbf{v}+\hat x+\mathbb{R}", r"\mathbf{v}+\hat{x}+\mathbb{R}"),
    (r"\begin{bmatrix}1&0\\0&1\end{bmatrix}", r"\begin{bmatrix}1 & 0 \\ 0 & 1\end{bmatrix}"),
    (r"\begin{cases}a&b\\c&d\end{cases}", r"\begin{cases}a & b \\ c & d\end{cases}"),
    (r"{ab}^{n}", r"{ab}^{n}"),
])
def test_native_omml_to_latex_to_omml(source: str, expected: str) -> None:
    original = OMMLConverter().convert(source)
    assert original.converted
    imported = OMMLImporter().import_element(original.element)
    assert imported.ast is not None
    assert to_latex(imported.ast) == expected
    restored = OMMLConverter().convert(expected)
    assert restored.converted
    renderer = UnicodeFormulaRenderer()
    assert renderer.render(restored.ast) == renderer.render(original.ast)


@pytest.mark.parametrize(("name", "pair"), [
    ("pmatrix", ("(", ")")), ("bmatrix", ("[", "]")), ("cases", ("{", "")),
])
def test_delimiter_properties_are_explicit_in_office_math(name: str, pair: tuple[str, str]) -> None:
    formula = r"\begin{" + name + r"}a&b\\c&d\end{" + name + "}"
    element = OMMLConverter().convert(formula).element
    assert tuple(
        next(element.iter(qn(tag))).get(qn("m:val")) for tag in ("m:begChr", "m:endChr")
    ) == pair


def test_deep_external_ast_preserves_source_instead_of_emitting_unreadable_xml() -> None:
    ast: FormulaNode = Text("x")
    for _ in range(130):
        ast = Root(ast)
    result = OMMLConverter().convert_ast(ast, fallback_source="source")
    assert not result.converted and result.element is None
    assert result.fallback_text == "source"
    assert result.warning == "formula nesting limit"


def test_literal_math_text_cannot_introduce_latex_commands() -> None:
    assert to_latex(Group(Text(r"\input{foo}$"))) == r"{\backslash{}input\{foo\}\$}"


@pytest.mark.parametrize("source", ["x^2^3", "x_i_j", "x^_1", "\\left\\"])
def test_malformed_script_or_delimiter_is_not_rewritten_as_valid_math(source: str) -> None:
    result = OMMLConverter().convert(source)
    assert not result.converted and result.element is None
    assert result.warning and result.fallback_text == source
