from __future__ import annotations

from dataclasses import dataclass, field


class FormulaNode:
    """Base type for the safe, non-executable formula AST."""


@dataclass(slots=True)
class MathAccent(FormulaNode):
    kind: str
    content: FormulaNode


@dataclass(slots=True)
class MathDelimiter(FormulaNode):
    begin: str
    content: FormulaNode
    end: str


@dataclass(slots=True)
class MathStyled(FormulaNode):
    style: str
    content: FormulaNode


@dataclass(slots=True)
class MathUnknown(FormulaNode):
    source: str


@dataclass(slots=True)
class Identifier(FormulaNode):
    value: str


@dataclass(slots=True)
class Number(FormulaNode):
    value: str


@dataclass(slots=True)
class Operator(FormulaNode):
    value: str


@dataclass(slots=True)
class Relation(FormulaNode):
    value: str


@dataclass(slots=True)
class Text(FormulaNode):
    value: str


@dataclass(slots=True)
class GreekLetter(FormulaNode):
    name: str
    value: str


@dataclass(slots=True)
class Sequence(FormulaNode):
    children: list[FormulaNode] = field(default_factory=list)


@dataclass(slots=True)
class Group(FormulaNode):
    content: FormulaNode


@dataclass(slots=True)
class Superscript(FormulaNode):
    base: FormulaNode
    exponent: FormulaNode


@dataclass(slots=True)
class Subscript(FormulaNode):
    base: FormulaNode
    subscript: FormulaNode


@dataclass(slots=True)
class SubSuperscript(FormulaNode):
    base: FormulaNode
    subscript: FormulaNode
    exponent: FormulaNode


@dataclass(slots=True)
class Fraction(FormulaNode):
    numerator: FormulaNode
    denominator: FormulaNode


@dataclass(slots=True)
class Root(FormulaNode):
    radicand: FormulaNode
    degree: FormulaNode | None = None


@dataclass(slots=True)
class Function(FormulaNode):
    name: str


@dataclass(slots=True)
class Nary(FormulaNode):
    symbol: str
    body: FormulaNode
    lower: FormulaNode | None = None
    upper: FormulaNode | None = None


@dataclass(slots=True)
class Limit(FormulaNode):
    operator: str
    body: FormulaNode
    lower: FormulaNode | None = None
    upper: FormulaNode | None = None


@dataclass(slots=True)
class Matrix(FormulaNode):
    rows: list[list[FormulaNode]]
    delimiter: str = "()"


@dataclass(slots=True)
class Cases(FormulaNode):
    rows: list[list[FormulaNode]]


def formula_children(node: FormulaNode) -> list[FormulaNode]:
    """Ordered semantic owners used by both the depth and integrity checks."""
    if isinstance(node, Sequence):
        return node.children
    if isinstance(node, (Group, MathStyled, MathAccent, MathDelimiter)):
        return [node.content]
    if isinstance(node, Fraction):
        return [node.numerator, node.denominator]
    if isinstance(node, Root):
        return ([node.degree] if node.degree is not None else []) + [node.radicand]
    if isinstance(node, Subscript):
        return [node.base, node.subscript]
    if isinstance(node, Superscript):
        return [node.base, node.exponent]
    if isinstance(node, SubSuperscript):
        return [node.base, node.subscript, node.exponent]
    if isinstance(node, (Nary, Limit)):
        return (
            ([node.lower] if node.lower is not None else [])
            + ([node.upper] if node.upper is not None else [])
            + [node.body]
        )
    if isinstance(node, (Matrix, Cases)):
        return [cell for row in node.rows for cell in row]
    return []


def within_depth_limit(root: FormulaNode) -> bool:
    """Leave room for enclosing table, run and document tags in ordinary XML readers."""
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if depth > 180:
            return False
        children = formula_children(node)
        if children:
            cost = 6 if isinstance(node, (Limit, Matrix, Cases)) else 2
            stack.extend((child, depth + cost) for child in children)
    return True
