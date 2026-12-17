"""Non-destructive validation for math candidates before renderer fallback."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .ast import FormulaNode
from .delimiters import strip_formula_delimiters
from .parser import FormulaParseError, FormulaParser


@dataclass(slots=True, frozen=True)
class FormulaValidation:
    valid: bool
    expression: str
    errors: tuple[str, ...] = ()
    ast: FormulaNode | None = None


class FormulaValidator:
    """Validate boundaries and parseability without discarding math content."""

    # Kept as an empty compatibility constant for older callers. A visible
    # failure marker must never be inserted into preview, TXT or DOCX output.
    failure_marker = ""

    def validate(self, source: str, *, parser: FormulaParser | None = None) -> FormulaValidation:
        delimited = strip_formula_delimiters(source)
        expression = delimited.expression_source.strip()
        errors: list[str] = []
        if not expression:
            errors.append("empty formula")
        if not self._balanced(expression, "{", "}"):
            errors.append("unclosed braces")
        # Square brackets also delimit mathematical intervals. Optional command
        # arguments such as ``\\sqrt[3]{x}`` are validated by the parser.
        errors.extend(self._environment_errors(expression))
        ast = None
        if not errors:
            try:
                ast = (parser or FormulaParser()).parse(expression)
            except RecursionError:
                errors.append("formula nesting limit")
            except FormulaParseError as exc:
                errors.append(str(exc))
        return FormulaValidation(not errors, expression, tuple(errors), ast)

    @staticmethod
    def _balanced(value: str, opening: str, closing: str) -> bool:
        depth = 0
        escaped = False
        for char in value:
            if escaped:
                escaped = False
                continue
            if char == "\\":
                escaped = True
                continue
            if char == opening:
                depth += 1
            elif char == closing:
                depth -= 1
                if depth < 0:
                    return False
        return depth == 0

    @staticmethod
    def _environment_errors(value: str) -> list[str]:
        starts = re.findall(r"\\begin\{([^}]+)\}", value)
        ends = re.findall(r"\\end\{([^}]+)\}", value)
        if starts != ends:
            return ["unclosed or mismatched environment"]
        return []
