from __future__ import annotations

import pytest
from lxml import etree

from cleantext_studio.math import (
    FormulaParser,
    OMMLConverter,
    PreviewFormulaRenderer,
    UnicodeFormulaRenderer,
)
from cleantext_studio.math.ast import Limit, Nary, Sequence

MATH_NS = {"m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}


def _text(element: etree._Element) -> str:
    return "".join(element.itertext()).replace(" ", "")


@pytest.mark.parametrize(
    ("source", "symbol", "lower", "upper", "operand"),
    [
        (r"\sum_{i=1}^{N} x_i", "∑", "i=1", "N", "x_(i)"),
        (r"\sum_i x_i", "∑", "i", "", "x_(i)"),
        (r"\sum^{N} x_i", "∑", "", "N", "x_(i)"),
        (r"\prod_{k=1}^{m} p_k", "∏", "k=1", "m", "p_(k)"),
        (r"\int_0^1 f(x)\,dx", "∫", "0", "1", "f(x)dx"),
        (r"\iint_D f(x,y)\,dx\,dy", "∬", "D", "", "f(x,y)dxdy"),
    ],
)
def test_parser_returns_complete_nary_semantics(
    source: str, symbol: str, lower: str, upper: str, operand: str
) -> None:
    node = FormulaParser().parse(source)
    assert isinstance(node, Nary)
    renderer = UnicodeFormulaRenderer()
    assert node.symbol == symbol
    assert renderer.render(node.lower).replace(" ", "") == lower if node.lower else lower == ""
    assert renderer.render(node.upper).replace(" ", "") == upper if node.upper else upper == ""
    assert renderer.render(node.body).replace(" ", "") == operand


@pytest.mark.parametrize(
    "source",
    [
        r"\lim_{n\to\infty} f_n(x)",
        r"\lim_{x\to0} \frac{\sin x}{x}",
    ],
)
def test_limit_is_a_semantic_ast_node(source: str) -> None:
    node = FormulaParser().parse(source)
    assert isinstance(node, Limit)
    assert node.operator == "lim"
    assert node.lower is not None
    assert not (isinstance(node.body, Sequence) and not node.body.children)


def test_nested_nary_owns_the_inner_nary_and_operand() -> None:
    outer = FormulaParser().parse(r"\sum_{i=1}^{N}\sum_{j=1}^{M} a_{ij}")
    assert isinstance(outer, Nary)
    assert isinstance(outer.body, Nary)
    assert "a" in UnicodeFormulaRenderer().render(outer.body.body)


def test_nary_binding_stops_at_the_next_additive_expression() -> None:
    ast = FormulaParser().parse(r"a+\sum_i x_i+b")
    assert isinstance(ast, Sequence)
    nary = next(child for child in ast.children if isinstance(child, Nary))
    assert UnicodeFormulaRenderer().render(nary.body) == "x_(i)"


def test_preview_and_unicode_preserve_operator_bounds_and_operand() -> None:
    for source, expected in [
        (r"\sum_{i=1}^{N}x_i", ("∑", "i=1", "N", "x")),
        (r"\lim_{n\to\infty}f_n(x)", ("lim", "n→∞", "f", "x")),
    ]:
        ast = FormulaParser().parse(source)
        fallback = UnicodeFormulaRenderer().render(ast)
        preview = PreviewFormulaRenderer().render(ast)
        for token in expected:
            assert token in fallback
            assert token in preview


def test_accented_nary_formulas_accept_grouped_or_single_atom_accents() -> None:
    for source in (
        r"\bar d=\frac{1}{N-1}\sum_{i=1}^{N-1}d_i",
        r"\bar{d}=\frac{1}{N-1}\sum_{i=1}^{N-1}d_i",
    ):
        result = OMMLConverter().convert(source)
        assert result.converted and result.element is not None


def test_nary_and_limit_omml_have_owned_semantic_children() -> None:
    nary_result = OMMLConverter().convert(r"\sum_{i=1}^{N} x_i")
    assert nary_result.converted and nary_result.element is not None
    nary = nary_result.element.xpath(".//m:nary", namespaces=MATH_NS)[0]
    assert _text(nary.xpath("./m:sub", namespaces=MATH_NS)[0]) == "i=1"
    assert _text(nary.xpath("./m:sup", namespaces=MATH_NS)[0]) == "N"
    assert _text(nary.xpath("./m:e", namespaces=MATH_NS)[0]) == "xi"

    limit_result = OMMLConverter().convert(r"\lim_{n\to\infty} f_n(x)")
    assert limit_result.converted and limit_result.element is not None
    root = limit_result.element
    functions = root.xpath(".//m:func", namespaces=MATH_NS)
    assert len(functions) == 1
    function = functions[0]
    assert _text(function.xpath("./m:fName/m:limLow/m:e", namespaces=MATH_NS)[0]) == "lim"
    assert _text(function.xpath("./m:fName/m:limLow/m:lim", namespaces=MATH_NS)[0]) == "n→∞"
    assert _text(function.xpath("./m:e", namespaces=MATH_NS)[0]) == "fn(x)"
    assert not root.xpath(
        ".//m:sSub[m:e//m:t[normalize-space(.)='lim']]", namespaces=MATH_NS
    )
