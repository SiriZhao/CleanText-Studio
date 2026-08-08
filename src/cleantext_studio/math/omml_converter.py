from __future__ import annotations

from dataclasses import dataclass
from typing import Any, cast

from docx.oxml.ns import qn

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
from .delimiters import strip_formula_delimiters
from .parser import FormulaParseError, FormulaParser
from .render_service import MathRenderService
from .renderers import UnicodeFormulaRenderer
from .validator import FormulaValidator


@dataclass(slots=True)
class OMMLConversionResult:
    element: Any | None
    converted: bool
    fallback_text: str
    warning: str | None = None
    ast: FormulaNode | None = None


class FormulaIntegrityChecker:
    """Validate semantic ownership, order and multiplicity in generated OMML."""

    def validate(self, ast: FormulaNode, element: Any) -> bool:
        try:
            if self._tokens(ast) != self._element_tokens(element):
                return False
            return all(
                (
                    self._validate_fractions(ast, element),
                    self._validate_roots(ast, element),
                    self._validate_scripts(ast, element),
                    self._validate_naries(ast, element),
                    self._validate_limits(ast, element),
                    self._validate_matrices(ast, element),
                )
            )
        except (AttributeError, IndexError, StopIteration, TypeError):
            return False

    def _validate_fractions(self, ast: FormulaNode, element: Any) -> bool:
        nodes = [node for node in self._walk(ast) if isinstance(node, Fraction)]
        actual = list(element.iter(qn("m:f")))
        return len(nodes) == len(actual) and all(
            self._tokens(node.numerator) == self._child_tokens(value, "m:num")
            and self._tokens(node.denominator) == self._child_tokens(value, "m:den")
            for node, value in zip(nodes, actual, strict=True)
        )

    def _validate_roots(self, ast: FormulaNode, element: Any) -> bool:
        nodes = [node for node in self._walk(ast) if isinstance(node, Root)]
        actual = list(element.iter(qn("m:rad")))
        return len(nodes) == len(actual) and all(
            self._tokens(node.radicand) == self._child_tokens(value, "m:e")
            and self._tokens(node.degree) == self._child_tokens(value, "m:deg")
            for node, value in zip(nodes, actual, strict=True)
        )

    def _validate_scripts(self, ast: FormulaNode, element: Any) -> bool:
        checks: list[tuple[type[FormulaNode], str, tuple[str, ...]]] = [
            (Subscript, "m:sSub", ("m:e", "m:sub")),
            (Superscript, "m:sSup", ("m:e", "m:sup")),
            (SubSuperscript, "m:sSubSup", ("m:e", "m:sub", "m:sup")),
        ]
        for node_type, tag, owners in checks:
            nodes = [node for node in self._walk(ast) if type(node) is node_type]
            actual = list(element.iter(qn(tag)))
            if len(nodes) != len(actual):
                return False
            for node, value in zip(nodes, actual, strict=True):
                script = cast(Subscript | Superscript | SubSuperscript, node)
                expected = [self._tokens(script.base)]
                if isinstance(script, (Subscript, SubSuperscript)):
                    expected.append(self._tokens(script.subscript))
                if isinstance(script, (Superscript, SubSuperscript)):
                    expected.append(self._tokens(script.exponent))
                if expected != [self._child_tokens(value, owner) for owner in owners]:
                    return False
        return True

    def _validate_naries(self, ast: FormulaNode, element: Any) -> bool:
        nodes = [node for node in self._walk(ast) if isinstance(node, Nary)]
        actual = list(element.iter(qn("m:nary")))
        if len(nodes) != len(actual):
            return False
        for node, value in zip(nodes, actual, strict=True):
            chars = list(value.iter(qn("m:chr")))
            if not chars or chars[0].get(qn("m:val")) != node.symbol:
                return False
            if self._tokens(node.lower) != self._child_tokens(value, "m:sub"):
                return False
            if self._tokens(node.upper) != self._child_tokens(value, "m:sup"):
                return False
            body = self._child_tokens(value, "m:e")
            if self._tokens(node.body) != body or (self._tokens(node.body) and not body):
                return False
        return True

    def _validate_limits(self, ast: FormulaNode, element: Any) -> bool:
        nodes = [node for node in self._walk(ast) if isinstance(node, Limit)]
        actual = list(element.iter(qn("m:func")))
        if len(nodes) != len(actual):
            return False
        for node, value in zip(nodes, actual, strict=True):
            names = self._children(value, "m:fName")
            bodies = self._children(value, "m:e")
            if len(names) != 1 or len(bodies) != 1:
                return False
            if self._element_tokens(names[0])[:1] != [node.operator]:
                return False
            lows = list(names[0].iter(qn("m:limLow")))
            uppers = list(names[0].iter(qn("m:limUpp")))
            if (node.lower is None) != (not lows) or (node.upper is None) != (not uppers):
                return False
            if node.lower is not None and self._child_tokens(lows[0], "m:lim") != self._tokens(node.lower):
                return False
            if node.upper is not None and self._child_tokens(uppers[0], "m:lim") != self._tokens(node.upper):
                return False
            if self._element_tokens(bodies[0]) != self._tokens(node.body):
                return False
        generic_lim = [
            value
            for value in element.iter(qn("m:sSub"))
            if self._child_tokens(value, "m:e") == ["lim"]
        ]
        return not generic_lim

    def _validate_matrices(self, ast: FormulaNode, element: Any) -> bool:
        nodes = [node for node in self._walk(ast) if isinstance(node, (Matrix, Cases))]
        actual = list(element.iter(qn("m:m")))
        if len(nodes) != len(actual):
            return False
        for node, matrix in zip(nodes, actual, strict=True):
            rows = self._children(matrix, "m:mr")
            if len(rows) != len(node.rows):
                return False
            for expected_row, row in zip(node.rows, rows, strict=True):
                cells = self._children(row, "m:e")
                if len(cells) != len(expected_row):
                    return False
                if [self._element_tokens(cell) for cell in cells] != [
                    self._tokens(cell) for cell in expected_row
                ]:
                    return False
        return True

    def _walk(self, node: FormulaNode | None) -> list[FormulaNode]:
        if node is None:
            return []
        result = [node]
        for child in self._node_children(node):
            result.extend(self._walk(child))
        return result

    @staticmethod
    def _node_children(node: FormulaNode) -> list[FormulaNode]:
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

    def _tokens(self, node: FormulaNode | None) -> list[str]:
        if node is None:
            return []
        if isinstance(node, (Identifier, Number, Operator, Relation, Text, GreekLetter)):
            value = self._normalize(node.value)
            return [value] if value else []
        if isinstance(node, Function):
            return [node.name]
        if isinstance(node, Limit):
            return [node.operator] + [
                token for child in self._node_children(node) for token in self._tokens(child)
            ]
        return [token for child in self._node_children(node) for token in self._tokens(child)]

    def _element_tokens(self, element: Any) -> list[str]:
        return [
            value
            for text in element.iter(qn("m:t"))
            if (value := self._normalize(text.text or ""))
        ]

    def _child_tokens(self, element: Any, tag: str) -> list[str]:
        children = self._children(element, tag)
        if len(children) != 1:
            return []
        return self._element_tokens(children[0])

    @staticmethod
    def _children(element: Any, tag: str) -> list[Any]:
        qualified = qn(tag)
        return [child for child in element if child.tag == qualified]

    @staticmethod
    def _normalize(value: str) -> str:
        return "".join(value.split())


class OMMLConverter:
    """Parse formula source and recursively generate native editable Office Math."""

    def __init__(self) -> None:
        self.parser = FormulaParser()
        self.renderer = MathRenderService()
        self.integrity = FormulaIntegrityChecker()
        self.fallback = UnicodeFormulaRenderer()
        self.validator = FormulaValidator()

    def convert(self, expression: str, display: bool = False) -> OMMLConversionResult:
        delimited = strip_formula_delimiters(expression)
        source = delimited.expression_source
        if len(source) > 20000:
            return OMMLConversionResult(None, False, source, "公式超过安全长度限制")
        validation = self.validator.validate(expression)
        if not validation.valid:
            return OMMLConversionResult(
                None,
                False,
                source,
                "; ".join(validation.errors),
            )
        try:
            ast = self.parser.parse(source)
            return self.convert_ast(
                ast,
                display=display or delimited.display,
                fallback_source=source,
            )
        except (FormulaParseError, ValueError, TypeError, RecursionError) as exc:
            return OMMLConversionResult(None, False, source, str(exc))

    def convert_ast(
        self,
        ast: FormulaNode,
        *,
        display: bool = False,
        fallback_source: str = "",
    ) -> OMMLConversionResult:
        """Render the authoritative AST already consumed by Preview/DocumentTree."""
        try:
            fallback = self.fallback.render(ast)
            element = self.renderer.render_omml(ast, display=display)
            if not self.integrity.validate(ast, element):
                return OMMLConversionResult(
                    None,
                    False,
                    fallback,
                    "公式语义完整性校验失败",
                    ast,
                )
            return OMMLConversionResult(element, True, fallback, ast=ast)
        except (ValueError, TypeError, RecursionError) as exc:
            return OMMLConversionResult(
                None,
                False,
                fallback_source or str(exc),
                str(exc),
                ast,
            )
