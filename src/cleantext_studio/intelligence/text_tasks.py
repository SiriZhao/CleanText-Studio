from __future__ import annotations

import re
from dataclasses import dataclass


class TextTooLongError(ValueError):
    """The source has a single structure that cannot be safely segmented."""


@dataclass(slots=True, frozen=True)
class TextChunk:
    text: str
    heading_context: tuple[str, ...]


@dataclass(slots=True, frozen=True)
class _Block:
    text: str
    headings: tuple[str, ...]
    atomic: bool = False


_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
_SENTENCE_END = re.compile(r"[.!?。！？][\"'”’）)\]]*(?=\s|$)")
_FENCED_START = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_MATH_START = re.compile(r"^\s*(\$\$|\\\[|\\begin\{)")
_MATH_END = re.compile(r"^\s*(\$\$|\\\]|\\end\{)")
_INLINE_ATOMIC = re.compile(
    r"(`+[^`\n]+`+|\$\$[^$]+\$\$|\$[^$\n]+\$|\\\(.+?\\\)|\\\[.+?\\\]"
    r"|https?://[^\s<>]+|[A-Za-z]:\\[^\r\n<>:\"|?*]*?\.(?:py|pyi|ts|tsx|js|jsx|json|ya?ml|toml|md|txt|docx?|pdf|csv|sql|rs|go|java|cs|cpp|html|css|sh|ps1|lock)(?![\w])"
    r"|[A-Za-z]:\\[^\s<>\"|?*]+"
    r"|(?<![\w])(?:\.\.?/)?[\w.@+-]+(?:/[\w.@+-]+)+)"
)


def split_text_for_context(text: str, *, max_characters: int = 5_000) -> list[TextChunk]:
    """Split long text at document boundaries without cutting code or display math.

    The limit is a conservative character budget, not a tokenizer measurement.
    Paragraph and sentence boundaries are preferred. Oversized fenced code or
    display-math blocks fail explicitly instead of being silently truncated.
    """
    if max_characters < 500:
        raise ValueError("max_characters must be at least 500.")
    if not text:
        return []
    blocks = _read_blocks(text)
    bounded: list[_Block] = []
    for block in blocks:
        if len(block.text) <= max_characters:
            bounded.append(block)
        elif block.atomic:
            raise TextTooLongError(
                "A code or display-math block is longer than the safe input limit. "
                "Split that block manually or raise the advanced context limit."
            )
        else:
            bounded.extend(
                _split_prose(block, max_characters)
            )

    chunks: list[TextChunk] = []
    current: list[str] = []
    current_headings: tuple[str, ...] = ()
    size = 0
    for block in bounded:
        addition = len(block.text) + (2 if current else 0)
        if current and size + addition > max_characters:
            chunks.append(TextChunk("\n\n".join(current), current_headings))
            current = []
            size = 0
        if not current:
            current_headings = block.headings
        current.append(block.text)
        size += len(block.text) + (2 if len(current) > 1 else 0)
    if current:
        chunks.append(TextChunk("\n\n".join(current), current_headings))
    return chunks


def _read_blocks(text: str) -> list[_Block]:
    lines = text.splitlines()
    blocks: list[_Block] = []
    paragraph: list[str] = []
    headings: list[str] = []
    atomic_lines: list[str] = []
    fence_end: str | None = None
    math_end: str | None = None

    def flush_paragraph() -> None:
        if paragraph:
            blocks.append(_Block("\n".join(paragraph), tuple(headings)))
            paragraph.clear()

    for line in lines:
        if fence_end is not None:
            atomic_lines.append(line)
            match = _FENCED_START.match(line)
            if match and match.group(1)[0] == fence_end[0] and len(match.group(1)) >= len(fence_end):
                blocks.append(_Block("\n".join(atomic_lines), tuple(headings), atomic=True))
                atomic_lines.clear()
                fence_end = None
            continue
        if math_end is not None:
            atomic_lines.append(line)
            if _MATH_END.match(line):
                blocks.append(_Block("\n".join(atomic_lines), tuple(headings), atomic=True))
                atomic_lines.clear()
                math_end = None
            continue

        fence = _FENCED_START.match(line)
        if fence:
            flush_paragraph()
            fence_end = fence.group(1)
            atomic_lines.append(line)
            continue
        math = _MATH_START.match(line)
        if math:
            flush_paragraph()
            marker = math.group(1)
            if marker == "$$":
                math_end = "$$"
            elif marker == r"\[":
                math_end = r"\]"
            else:
                math_end = r"\end{"
            atomic_lines.append(line)
            inline_math_end = (
                marker == "$$" and line.strip().count("$$") >= 2
            ) or (marker == r"\[" and r"\]" in line) or r"\end{" in line
            if inline_math_end:
                blocks.append(_Block("\n".join(atomic_lines), tuple(headings), atomic=True))
                atomic_lines.clear()
                math_end = None
            continue

        if not line.strip():
            flush_paragraph()
            continue
        heading = _HEADING.match(line)
        if heading:
            flush_paragraph()
            level = len(line.lstrip()) - len(line.lstrip().lstrip("#"))
            headings[:] = headings[: max(0, level - 1)]
            headings.append(heading.group(1).strip())
        paragraph.append(line)

    if fence_end is not None or math_end is not None:
        raise TextTooLongError(
            "The source contains an unclosed code or display-math block. "
            "Close the block before using long-text generation."
        )
    flush_paragraph()
    return blocks


def _split_prose(block: _Block, maximum: int) -> list[_Block]:
    pieces: list[_Block] = []
    remaining = block.text
    while len(remaining) > maximum:
        boundary = _preferred_boundary(remaining, maximum)
        if boundary <= 0:
            raise TextTooLongError(
                "A long text segment has no safe split point. Add paragraph breaks "
                "or shorten a single indivisible expression."
            )
        piece = remaining[:boundary].rstrip()
        remaining = remaining[boundary:].lstrip()
        if not piece or not remaining:
            raise TextTooLongError("The source could not be split without dropping content.")
        pieces.append(_Block(piece, block.headings))
    if remaining:
        pieces.append(_Block(remaining, block.headings))
    return pieces


def _preferred_boundary(text: str, maximum: int) -> int:
    protected: list[tuple[int, int]] = [
        match.span() for match in _INLINE_ATOMIC.finditer(text)
    ]
    safe_points: list[int] = []
    for match in _SENTENCE_END.finditer(text):
        point = match.end()
        if not any(start < point < end for start, end in protected):
            safe_points.append(point)
    fitting = [point for point in safe_points if point <= maximum]
    if fitting:
        return fitting[-1]
    # Fall back to a whitespace boundary while avoiding inline code and math.
    for point in range(min(maximum, len(text) - 1), 0, -1):
        if text[point].isspace() and not any(
            start < point < end for start, end in protected
        ):
            return point
    return maximum if not any(start < maximum < end for start, end in protected) else 0
