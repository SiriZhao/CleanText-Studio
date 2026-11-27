from __future__ import annotations

from copy import deepcopy

from docx.oxml.ns import qn

from cleantext_studio.math import FormulaParser, WordOMMLRenderer
from cleantext_studio.math.ast import Function, Limit, Sequence, Subscript
from cleantext_studio.math.omml_converter import FormulaIntegrityChecker


def test_integrity_rejects_swapped_fraction_ownership() -> None:
    ast = FormulaParser().parse(r"\frac{a}{b}")
    element = WordOMMLRenderer().render(ast)
    fraction = next(element.iter(qn("m:f")))
    numerator, denominator = list(fraction)
    fraction.remove(numerator)
    fraction.remove(denominator)
    fraction.extend((denominator, numerator))
    assert not FormulaIntegrityChecker().validate(ast, element)


def test_integrity_rejects_nary_operand_moved_to_a_sibling() -> None:
    ast = FormulaParser().parse(r"\sum_{i=1}^{N}x_i")
    element = WordOMMLRenderer().render(ast)
    nary = next(element.iter(qn("m:nary")))
    body = next(child for child in nary if child.tag == qn("m:e"))
    body_content = list(body)
    for child in body_content:
        body.remove(child)
        element.append(child)
    assert not FormulaIntegrityChecker().validate(ast, element)


def test_integrity_rejects_generic_subscript_as_a_limit() -> None:
    ast = FormulaParser().parse(r"\lim_{n\to\infty}f_n(x)")
    assert isinstance(ast, Limit) and ast.lower is not None
    impostor = Sequence([Subscript(Function("lim"), ast.lower), deepcopy(ast.body)])
    element = WordOMMLRenderer().render(impostor)
    assert not FormulaIntegrityChecker().validate(ast, element)


def test_integrity_rejects_duplicate_tokens() -> None:
    ast = FormulaParser().parse(r"\sqrt{x}")
    element = WordOMMLRenderer().render(ast)
    radical = next(element.iter(qn("m:rad")))
    body = next(child for child in radical if child.tag == qn("m:e"))
    body.append(deepcopy(body[0]))
    assert not FormulaIntegrityChecker().validate(ast, element)
