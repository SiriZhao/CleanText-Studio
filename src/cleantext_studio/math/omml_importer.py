"""Import Word Office Math Markup into the safe formula AST.

The importer is deliberately conservative: supported OMML becomes the same
non-executable AST used by Preview and DOCX export, while unknown OMML keeps the
full source visible and reports a warning instead of dropping part of it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from lxml import etree  # type: ignore[import-untyped]

from .ast import (
    Cases,
    FormulaNode,
    Fraction,
    Function,
    Limit,
    MathAccent,
    MathDelimiter,
    MathStyled,
    Matrix,
    Nary,
    Root,
    Sequence,
    Subscript,
    SubSuperscript,
    Superscript,
    Text,
)
from .parser import FUNCTIONS

MATH_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
ACCENT_CHARS = {
    "\u02c6": "hat",
    "\u00af": "bar",
    "\u20d7": "vec",
    "\u02d9": "dot",
    "\u02dc": "tilde",
}


class UnsupportedOmml(ValueError):
    pass


@dataclass(slots=True)
class OMMLImportResult:
    ast: FormulaNode | None
    fallback_text: str
    unsupported: bool = False
    warnings: list[str] = field(default_factory=list)


class OMMLImporter:
    """Parse a bounded OMML subtree into the canonical formula AST."""

    def import_element(self, element: Any) -> OMMLImportResult:
        try:
            ast = self._parse(element)
            return OMMLImportResult(ast, self._plain_text(element))
        except UnsupportedOmml as exc:
            raw = etree.tostring(element, encoding="unicode")
            return OMMLImportResult(
                None,
                raw,
                unsupported=True,
                warnings=[f"unsupported_omml: {exc}"],
            )
        except (TypeError, ValueError, RecursionError) as exc:
            raw = etree.tostring(element, encoding="unicode")
            return OMMLImportResult(
                None,
                raw,
                unsupported=True,
                warnings=[f"omml_import_error: {exc}"],
            )

    def _parse(self, element: Any) -> FormulaNode:
        name = self._name(element)
        if name in {"oMathPara", "oMath", "e", "num", "den", "sub", "sup", "deg", "lim"}:
            return self._parse_children(element)
        if name == "r":
            text = Text(self._text(element))
            style = self._property_value(element, "rPr", "sty")
            script = self._property_value(element, "rPr", "scr")
            if script in {"script", "double-struck"}:
                return MathStyled(script, text)
            if style == "p" and text.value in FUNCTIONS:
                return Function(text.value)
            styles = {"p": "roman", "b": "bold", "i": "italic"}
            return MathStyled(styles[style], text) if style in styles else text
        if name == "f":
            return Fraction(self._required(element, "num"), self._required(element, "den"))
        if name == "sSub":
            return Subscript(self._required(element, "e"), self._required(element, "sub"))
        if name == "sSup":
            return Superscript(self._required(element, "e"), self._required(element, "sup"))
        if name == "sSubSup":
            return SubSuperscript(
                self._required(element, "e"),
                self._required(element, "sub"),
                self._required(element, "sup"),
            )
        if name == "rad":
            degree = self._optional(element, "deg")
            return Root(self._required(element, "e"), degree)
        if name == "acc":
            char = self._property_value(element, "accPr", "chr") or "ˆ"
            if char not in ACCENT_CHARS:
                raise UnsupportedOmml("m:acc character")
            return MathAccent(ACCENT_CHARS[char], self._required(element, "e"))
        if name == "bar":
            position = self._property_value(element, "barPr", "pos") or "top"
            kind = "underline" if position == "bot" else "bar"
            return MathAccent(kind, self._required(element, "e"))
        if name == "d":
            begin = self._property_value(element, "dPr", "begChr", "(")
            end = self._property_value(element, "dPr", "endChr", ")")
            if len(self._children(element, "e")) != 1:
                raise UnsupportedOmml("m:d argument count")
            content = self._parse_children(element)
            if isinstance(content, Matrix) and not content.delimiter:
                if begin == "{" and not end:
                    return Cases(content.rows)
                if (begin, end) in {("(", ")"), ("[", "]")}:
                    return Matrix(content.rows, begin + end)
            return MathDelimiter(begin, content, end)
        if name == "nary":
            symbol = self._property_value(element, "naryPr", "chr") or "\u2211"
            lower = self._optional(element, "sub")
            upper = self._optional(element, "sup")
            body = self._required(element, "e")
            return Nary(symbol, body, lower, upper)
        if name == "func":
            return self._function(element)
        if name == "m":
            return Matrix(self._matrix_rows(element), "")
        if name in {
            "oMathParaPr",
            "oMathPr",
            "rPr",
            "fPr",
            "sSubPr",
            "sSupPr",
            "sSubSupPr",
            "radPr",
            "dPr",
            "accPr",
            "barPr",
            "naryPr",
            "funcPr",
            "mPr",
            "mr",
            "t",
        }:
            return Sequence([])
        raise UnsupportedOmml(name)

    def _function(self, element: Any) -> FormulaNode:
        name_element = self._child(element, "fName")
        body_element = self._child(element, "e")
        if name_element is None or body_element is None:
            raise UnsupportedOmml("m:func without fName/e")
        low = name_element.find(f"{{{MATH_NS}}}limLow")
        upper = name_element.find(f"{{{MATH_NS}}}limUpp")
        if upper is not None and low is None:
            low = upper.find(f"{{{MATH_NS}}}e/{{{MATH_NS}}}limLow")
        if low is not None or upper is not None:
            wrapper = low if low is not None else upper
            first_operator = self._child(wrapper, "e")
            operator = (
                self._text(first_operator)
                if first_operator is not None
                else self._text(name_element)
            )
            lower = None
            if low is not None:
                lower_node = low.find(f"{{{MATH_NS}}}lim")
                lower = self._parse_children(lower_node) if lower_node is not None else None
            upper_value = None
            if upper is not None:
                upper_node = upper.find(f"{{{MATH_NS}}}lim")
                upper_value = self._parse_children(upper_node) if upper_node is not None else None
            return Limit(operator.strip() or "lim", self._parse_children(body_element), lower, upper_value)
        name = self._text(name_element).strip()
        body = self._parse_children(body_element)
        return Sequence([Function(name or "f"), body]) if name else body

    def _matrix_rows(self, element: Any) -> list[list[FormulaNode]]:
        rows: list[list[FormulaNode]] = []
        for row in self._children(element, "mr"):
            cells = [self._parse_children(cell) for cell in self._children(row, "e")]
            rows.append(cells)
        return rows

    def _parse_children(self, element: Any) -> FormulaNode:
        nodes: list[FormulaNode] = []
        for child in element:
            if not self._is_math(child):
                continue
            if self._name(child) in {
                "oMathParaPr",
                "oMathPr",
                "rPr",
                "fPr",
                "sSubPr",
                "sSupPr",
                "sSubSupPr",
                "radPr",
                "dPr",
                "accPr",
                "barPr",
                "naryPr",
                "funcPr",
                "mPr",
            }:
                continue
            nodes.append(self._parse(child))
        if not nodes:
            return Text("")
        return nodes[0] if len(nodes) == 1 else Sequence(nodes)

    @staticmethod
    def _child(element: Any, name: str) -> Any | None:
        qualified = f"{{{MATH_NS}}}{name}"
        return next((child for child in element if child.tag == qualified), None)

    @staticmethod
    def _children(element: Any, name: str) -> list[Any]:
        qualified = f"{{{MATH_NS}}}{name}"
        return [child for child in element if child.tag == qualified]

    @staticmethod
    def _required(element: Any, name: str) -> FormulaNode:
        child = OMMLImporter._child(element, name)
        if child is None:
            raise UnsupportedOmml(f"missing m:{name}")
        return OMMLImporter()._parse_children(child)

    @staticmethod
    def _optional(element: Any, name: str) -> FormulaNode | None:
        child = OMMLImporter._child(element, name)
        if child is None:
            return None
        parsed = OMMLImporter()._parse_children(child)
        return None if isinstance(parsed, Text) and not parsed.value else parsed

    @classmethod
    def _property_value(
        cls, element: Any, properties_name: str, value_name: str, default: str = ""
    ) -> str:
        properties = cls._child(element, properties_name)
        if properties is None:
            return default
        value = cls._child(properties, value_name)
        if value is None:
            return default
        return str(value.get(f"{{{MATH_NS}}}val", default))

    @staticmethod
    def _text(element: Any) -> str:
        return "".join(text.text or "" for text in element.iter(f"{{{MATH_NS}}}t"))

    @staticmethod
    def _plain_text(element: Any) -> str:
        return "".join(text.text or "" for text in element.iter(f"{{{MATH_NS}}}t"))

    @staticmethod
    def _name(element: Any) -> str:
        tag = str(element.tag)
        return tag.rsplit("}", 1)[-1]

    @staticmethod
    def _is_math(element: Any) -> bool:
        return str(element.tag).startswith(f"{{{MATH_NS}}}")
