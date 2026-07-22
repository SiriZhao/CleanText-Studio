"""Non-destructive validation for math candidates before renderer fallback."""

from __future__ import annotations

from dataclasses import dataclass

from .delimiters import strip_formula_delimiters
from .parser import FormulaParseError, FormulaParser


@dataclass(slots=True, frozen=True)
class FormulaValidation:
    valid: bool
    expression: str
    errors: tuple[str, ...] = ()


class FormulaValidator:
    """Validate boundaries and parseability without silently discarding math."""

    failure_marker = "[公式解析失败]"

    def validate(self, source: str) -> FormulaValidation:
        delimited = strip_formula_delimiters(source)
        expression = delimited.expression_source.strip()
        errors: list[str] = []
        if not expression:
            errors.append("empty formula")
        if not self._balanced(expression, "{", "}"):
            errors.append("unclosed braces")
        if not self._balanced(expression, "[", "]"):
            errors.append("unclosed brackets")
        environments = self._environment_errors(expression)
        errors.extend(environments)
        if not errors:
            try:
                FormulaParser().parse(expression)
            except FormulaParseError as exc:
                errors.append(str(exc))
        return FormulaValidation(not errors, expression, tuple(errors))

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
        import re

        starts = re.findall(r"\\begin\{([^}]+)\}", value)
        ends = re.findall(r"\\end\{([^}]+)\}", value)
        if starts != ends:
            return ["unclosed or mismatched environment"]
        return []
