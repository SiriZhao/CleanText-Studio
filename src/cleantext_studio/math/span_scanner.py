"""Lossless state-machine scanner for explicit mathematical source spans."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from enum import StrEnum

from .ast import FormulaNode
from .parser import FormulaParseError, FormulaParser


class MathParseStatus(StrEnum):
    NATIVE_AST = "native_ast"
    SAFE_FALLBACK = "safe_fallback"
    INVALID_SOURCE = "invalid_source"


@dataclass(slots=True)
class MathSourceNode:
    node_id: str
    source_latex: str
    delimiter_type: str
    inline_or_block: str
    source_start: int
    source_end: int
    parent_node_id: str | None = None
    table_id: str | None = None
    row_index: int | None = None
    column_index: int | None = None
    equation_number: str | None = None
    parsed_ast: FormulaNode | None = None
    parse_status: MathParseStatus = MathParseStatus.SAFE_FALLBACK
    warnings: list[str] = field(default_factory=list)

    @property
    def source_text(self) -> str:
        return self.source_latex


class MathSpanScanner:
    """Scan explicit math delimiters without regex-based body matching.

    The scanner walks the source once, honours escaped delimiters, skips fenced
    code, keeps brace nesting untouched and supports multi-line display spans.
    Returned offsets are absolute, half-open character ranges.
    """

    _environment_start = re.compile(
        r"\\begin\{(equation\*?|align\*?|aligned|cases|matrix|pmatrix|bmatrix)\}"
    )

    def scan(self, text: str, *, offset: int = 0) -> list[MathSourceNode]:
        spans: list[MathSourceNode] = []
        index = 0
        fenced = False
        while index < len(text):
            if self._at_fence(text, index):
                fenced = not fenced
                index = self._line_end(text, index)
                continue
            if fenced:
                index += 1
                continue
            if self._escaped(text, index):
                index += 1
                continue
            match = self._environment_start.match(text, index)
            if match:
                end_token = f"\\end{{{match.group(1)}}}"
                end = self._find_token(text, match.end(), end_token)
                spans.append(
                    self._node(text, index, len(text) if end < 0 else end + len(end_token),
                               "environment", "block", offset, end < 0)
                )
                index = spans[-1].source_end - offset
                continue
            opening: str | None = None
            closing: str | None = None
            kind = "inline"
            delimiter = ""
            if text.startswith("$$", index):
                opening, closing, kind, delimiter = "$$", "$$", "block", "double_dollar"
            elif text[index] == "$":
                if self._currency_start(text, index):
                    index += 1
                    continue
                opening, closing, delimiter = "$", "$", "dollar"
            elif text.startswith(r"\(", index):
                opening, closing, delimiter = r"\(", r"\)", "parenthesis"
            elif text.startswith(r"\[", index):
                opening, closing, kind, delimiter = r"\[", r"\]", "block", "bracket"
            if opening is None or closing is None:
                index += 1
                continue
            end = self._find_token(text, index + len(opening), closing)
            stop = len(text) if end < 0 else end + len(closing)
            spans.append(self._node(text, index, stop, delimiter, kind, offset, end < 0))
            index = stop
        return spans

    def _node(
        self,
        text: str,
        start: int,
        end: int,
        delimiter: str,
        kind: str,
        offset: int,
        unclosed: bool,
    ) -> MathSourceNode:
        source = text[start:end]
        expression = self._expression(source, delimiter)
        tag = re.search(r"\\tag\{([^{}]+)\}", expression)
        equation_number = f"({tag.group(1)})" if tag else None
        parse_source = re.sub(r"\\tag\{[^{}]+\}", "", expression).strip()
        digest = hashlib.sha256(
            f"{offset + start}:{offset + end}:{source}".encode()
        ).hexdigest()[:20]
        warnings: list[str] = []
        ast: FormulaNode | None = None
        status = MathParseStatus.NATIVE_AST
        if unclosed:
            status = MathParseStatus.INVALID_SOURCE
            warnings.append(f"unclosed {delimiter} formula at {offset + start}")
        else:
            try:
                ast = FormulaParser().parse(parse_source)
            except FormulaParseError as exc:
                status = MathParseStatus.SAFE_FALLBACK
                warnings.append(str(exc))
        return MathSourceNode(
            node_id=f"math-{digest}",
            source_latex=parse_source,
            delimiter_type=delimiter,
            inline_or_block=kind,
            source_start=offset + start,
            source_end=offset + end,
            equation_number=equation_number,
            parsed_ast=ast,
            parse_status=status,
            warnings=warnings,
        )

    @staticmethod
    def _expression(source: str, delimiter: str) -> str:
        if delimiter == "double_dollar" and source.endswith("$$"):
            return source[2:-2].strip()
        if delimiter == "dollar" and source.endswith("$"):
            return source[1:-1].strip()
        if delimiter in {"parenthesis", "bracket"} and len(source) >= 4:
            return source[2:-2].strip()
        return source.strip()

    @staticmethod
    def _escaped(text: str, index: int) -> bool:
        slashes = 0
        cursor = index - 1
        while cursor >= 0 and text[cursor] == "\\":
            slashes += 1
            cursor -= 1
        return slashes % 2 == 1

    @staticmethod
    def _currency_start(text: str, index: int) -> bool:
        """Reject currency prefixes without rejecting closed numeric math.

        ``$0$`` is intentional math, while ``$199`` and prices such as
        ``$0.15/百万token`` are prose. The check is deliberately local so a
        later price marker cannot be mistaken for the closing math delimiter.
        """
        if re.match(r"\$/[\u4e00-\u9fffA-Za-z]", text[index:]):
            return True
        match = re.match(r"\$\s*\d+(?:[.,]\d+)?", text[index:])
        if match is None:
            return False
        end = index + match.end()
        if end < len(text) and text[end] == "$":
            return False
        line_end = text.find("\n", end)
        if line_end < 0:
            line_end = len(text)
        closing = text.find("$", end, line_end)
        if closing >= 0:
            candidate = text[index + 1 : closing].strip()
            # Numeric constants and numeric tuples are valid explicit math.
            if re.fullmatch(r"\d+(?:[.,]\d+)*", candidate):
                return False
            # A unit/description between two price markers is currency prose,
            # not one large mathematical span crossing table cells.
            if re.search(r"[\u4e00-\u9fff]", candidate):
                return True
        following = text[end : end + 2]
        if following.startswith("/") and len(following) > 1:
            return not following[1].isdigit()
        return closing < 0 and (
            end >= len(text) or text[end].isspace() or text[end] in "。；，,|)）"
        )

    def _find_token(self, text: str, start: int, token: str) -> int:
        cursor = start
        while cursor <= len(text) - len(token):
            if text.startswith(token, cursor) and not self._escaped(text, cursor):
                return cursor
            cursor += 1
        return -1

    @staticmethod
    def _at_fence(text: str, index: int) -> bool:
        return (index == 0 or text[index - 1] == "\n") and text.startswith("```", index)

    @staticmethod
    def _line_end(text: str, index: int) -> int:
        end = text.find("\n", index)
        return len(text) if end < 0 else end + 1
