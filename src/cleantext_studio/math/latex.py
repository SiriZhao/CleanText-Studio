"""Serialize structural Office Math as the supported Markdown math dialect."""

from __future__ import annotations

from .ast import (
    Cases,
    FormulaNode,
    Fraction,
    Function,
    GreekLetter,
    Group,
    Identifier,
    Limit,
    MathAccent,
    MathDelimiter,
    MathStyled,
    Matrix,
    Nary,
    Number,
    Operator,
    Relation,
    Root,
    Sequence,
    Subscript,
    SubSuperscript,
    Superscript,
    Text,
)
from .parser import FUNCTIONS

_ESCAPES = str.maketrans({
    **{c: "\\" + c for c in "#$%&_{}"},
    "\\": r"\backslash{}",
    "^": r"\text{\textasciicircum}",
    "~": r"\text{\textasciitilde}",
})
_NARY = {"∑": r"\sum", "∏": r"\prod", "∫": r"\int", "∬": r"\iint"}
_STYLES = {
    "bold": "mathbf", "italic": "mathit", "roman": "mathrm",
    "script": "mathcal", "double-struck": "mathbb",
}


def _delimiter(value: str) -> str:
    return {"": ".", "{": r"\{", "}": r"\}", "⟨": r"\langle ", "⟩": r"\rangle "}.get(
        value, value.translate(_ESCAPES)
    )


def to_latex(node: FormulaNode) -> str:
    """Use explicit owners for scripts, bounds and fractions instead of joining m:t."""
    if isinstance(node, (Text, Number, Identifier, Operator, Relation, GreekLetter)):
        return node.value.translate(_ESCAPES)
    if isinstance(node, Function):
        if node.name in FUNCTIONS:
            return "\\" + node.name + " "
        return r"\operatorname{" + node.name.translate(_ESCAPES) + "}"
    if isinstance(node, Sequence):
        return "".join(to_latex(item) for item in node.children)
    if isinstance(node, Group):
        return "{" + to_latex(node.content) + "}"
    if isinstance(node, MathAccent):
        return "\\" + node.kind + "{" + to_latex(node.content) + "}"
    if isinstance(node, MathStyled):
        return "\\" + _STYLES[node.style] + "{" + to_latex(node.content) + "}"
    if isinstance(node, MathDelimiter):
        return (
            r"\left" + _delimiter(node.begin) + to_latex(node.content)
            + r"\right" + _delimiter(node.end)
        )
    if isinstance(node, Fraction):
        return r"\frac{" + to_latex(node.numerator) + "}{" + to_latex(node.denominator) + "}"
    if isinstance(node, Root):
        degree = f"[{to_latex(node.degree)}]" if node.degree is not None else ""
        return r"\sqrt" + degree + "{" + to_latex(node.radicand) + "}"
    if isinstance(node, (Superscript, Subscript, SubSuperscript)):
        value = to_latex(node.base)
        if len(value) != 1:
            value = "{" + value + "}"
        lower = node.subscript if isinstance(node, (Subscript, SubSuperscript)) else None
        upper = node.exponent if isinstance(node, (Superscript, SubSuperscript)) else None
        return value + _bounds(lower, upper)
    if isinstance(node, (Nary, Limit)):
        if isinstance(node, Limit):
            symbol = r"\lim" if node.operator == "lim" else to_latex(Function(node.operator))
        else:
            symbol = _NARY.get(node.symbol, node.symbol.translate(_ESCAPES))
        return symbol + _bounds(node.lower, node.upper) + "{" + to_latex(node.body) + "}"
    if isinstance(node, (Matrix, Cases)):
        environment = "cases" if isinstance(node, Cases) else {
            "()": "pmatrix", "[]": "bmatrix", "": "matrix"
        }[node.delimiter]
        rows = [" & ".join(to_latex(item) for item in row) for row in node.rows]
        return "\\begin{" + environment + "}" + r" \\ ".join(rows) + "\\end{" + environment + "}"
    raise TypeError(type(node).__name__)


def _bounds(lower: FormulaNode | None, upper: FormulaNode | None) -> str:
    return (
        ("_{" + to_latex(lower) + "}" if lower is not None else "")
        + ("^{" + to_latex(upper) + "}" if upper is not None else "")
    )
