"""Lossless state-machine scanner for explicit mathematical source spans."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum

from cleantext_studio.document.literals import CODE_SPAN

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
    _ticks = re.compile(r"`+|~+")
    _candidate = re.compile(r"[$\\\x60~]")
    _currency_unit = re.compile(r"\$/[\u4e00-\u9fffA-Za-z]")
    _currency_prefix = re.compile(r"\$\s*\d+(?:[.,]\d+)?")

    def scan(self, text: str, *, offset: int = 0) -> list[MathSourceNode]:
        return [
            self._node(text, start, end, delimiter, kind, offset, unclosed)
            for start, end, delimiter, kind, unclosed in self.boundaries(text)
        ]

    def ranges(self, text: str) -> Iterator[tuple[int, int]]:
        """Yield protected half-open ranges without parsing their contents."""
        for start, end, *_ in self.boundaries(text):
            yield start, end

    def boundaries(self, text: str) -> Iterator[tuple[int, int, str, str, bool]]:
        index = 0
        while index < len(text):
            candidate = self._candidate.search(text, index)
            if candidate is None:
                break
            index = candidate.start()
            if text[index] in "`~":
                if (
                    text.startswith(text[index] * 3, index)
                    and not text[text.rfind("\n", 0, index) + 1 : index].strip()
                ):
                    line_end = self._line_end(text, index)
                    count = len(text[index:line_end]) - len(
                        text[index:line_end].lstrip(text[index])
                    )
                    closing_fence = re.compile(
                        r"(?m)^[ \t]*" + text[index] + "{" + str(count) + r",}[ \t]*$"
                    )
                    closed = closing_fence.search(text, line_end)
                    index = closed.end() if closed else len(text)
                    continue
                code = CODE_SPAN.match(text, index)
                run = code or self._ticks.match(text, index)
                index = run.end() if run else index + 1
                continue
            if text.startswith("\\\\", index):
                index += 2
                continue
            match = self._environment_start.match(text, index)
            if match:
                end_token = f"\\end{{{match.group(1)}}}"
                end = self._find_token(text, match.end(), end_token)
                stop = self._line_end(text, index) if end < 0 else end + len(end_token)
                yield index, stop, "environment", "block", end < 0
                index = stop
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
            if kind == "inline" and end >= 0 and "\n" in text[index:end]:
                end = -1
            stop = self._line_end(text, index) if end < 0 else end + len(closing)
            yield index, stop, delimiter, kind, end < 0
            index = stop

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
        digest = hashlib.sha256(f"{offset + start}:{offset + end}:{source}".encode()).hexdigest()[
            :20
        ]
        warnings: list[str] = []
        ast: FormulaNode | None = None
        status = MathParseStatus.NATIVE_AST
        if unclosed:
            status = MathParseStatus.INVALID_SOURCE
            warnings.append(f"unclosed {delimiter} formula at {offset + start}")
        else:
            try:
                ast = FormulaParser().parse(parse_source)
            except RecursionError:
                status = MathParseStatus.SAFE_FALLBACK
                warnings.append("formula nesting limit")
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

    @classmethod
    def _currency_start(cls, text: str, index: int) -> bool:
        """Reject currency prefixes without rejecting closed numeric math.

        ``$0$`` is intentional math, while ``$199`` and prices such as
        ``$0.15/百万token`` are prose. The check is deliberately local so a
        later price marker cannot be mistaken for the closing math delimiter.
        """
        if cls._currency_unit.match(text, index):
            return True
        match = cls._currency_prefix.match(text, index)
        if match is None:
            return False
        end = match.end()
        if end < len(text) and text[end] == "$":
            return False
        line_end = text.find("\n", end)
        if line_end < 0:
            line_end = len(text)
        closing = text.find("$", end, line_end)
        if closing >= 0:
            if (
                closing + 1 < len(text)
                and text[closing + 1].isnumeric()
                and ("|" in text[end:closing] or "｜" in text[end:closing])
            ):
                return True
            candidate = text[index + 1 : closing].strip()
            # Numeric constants and numeric tuples are valid explicit math.
            if re.fullmatch(r"\d+(?:[.,]\d+)*", candidate):
                return False
            # A unit/description between two price markers is currency prose,
            # not one large mathematical span crossing table cells.
            if re.search(r"[\u4e00-\u9fff]", candidate) or (
                text[closing - 1].isspace()
                and re.search(r"[A-Za-z]{2,}|[,;|]", candidate)
                and not re.search(r"[=+^*/\\]", candidate)
            ):
                return True
        following = text[end : end + 2]
        if following.startswith("/") and len(following) > 1:
            return not following[1].isdigit()
        return closing < 0 and (
            end >= len(text) or text[end].isspace() or text[end] in "。；，,|)）"
        )

    def _find_token(self, text: str, start: int, token: str) -> int:
        cursor = text.find(token, start)
        while cursor >= 0 and self._escaped(text, cursor):
            cursor = text.find(token, cursor + 1)
        return cursor

    @staticmethod
    def _line_end(text: str, index: int) -> int:
        end = text.find("\n", index)
        return len(text) if end < 0 else end + 1
