from __future__ import annotations

import re
import time
from bisect import bisect_right
from collections import Counter
from dataclasses import replace

import emoji
from bs4 import BeautifulSoup

from cleantext_studio.document.normalizer import SafeUnicodeNormalizer
from cleantext_studio.document.scripts import (
    Script,
    ScriptContext,
    is_sentence_complete,
    needs_joining_space,
    script_counts,
)
from cleantext_studio.document.structure import HeadingDetector
from cleantext_studio.document.tables import TableDetector, TableRegion, TableSourceType
from cleantext_studio.math import (
    MathDetector,
    MathNormalizer,
    MathSpanScanner,
    detect_math_warnings,
)
from cleantext_studio.math.protector import FormulaShield, ProtectedMath
from cleantext_studio.models import (
    CleaningChange,
    CleanOptions,
    CleanResult,
    CleanStats,
    InlineRun,
    InlineRunType,
    LinkMode,
    ListMode,
    MergeLevel,
    ResidualWarning,
    TextBlock,
    TextBlockType,
)

from .ai_pattern_cleaner import AIPatternCleaner
from .layout import ParagraphLayoutEngine
from .markdown_cleaner import LIST, InlineLiterals, MarkdownCleaner, marker_index
from .paragraph_formatter import ParagraphFormatter
from .residuals import detect_block_residuals
from .tables import TableCellCleaningPipeline, parse_table
from .url_cleaner import URLCleaner

NUMBERED = re.compile(
    r"^(?:第一[章节篇部]|[一二三四五六七八九十]+、|（[一二三四五六七八九十]+）|"
    r"\d+(?:\.\d+){1,3}(?:\s+|$))"
)
TABLE = re.compile(r"^\s*\|.*\|\s*$")
END = re.compile(r"[。！？.!?；;]$")
STEP = re.compile(r"^(?:第[一二三四五六七八九十]+步|步骤\s*\d+|Step\s+\d+)")
REFERENCE = re.compile(r"^\s*(?:\[\d+]|\d+\.\s+).*(?:19|20)\d{2}")
HTML_TABLE = re.compile(r"<table", re.IGNORECASE)
DECORATIONS = "◆◇■□●○▶▷★☆🔹🔸"


def _normalize(text: str) -> str:
    text = SafeUnicodeNormalizer().normalize(text)
    text = re.sub(r"(?<=[\u4e00-\u9fff]),(?=(?:\s|$|[\u4e00-\u9fff]))", "，", text)
    return text


def _html_to_text(text: str) -> str:
    if not re.search(r"</?(?:p|br|strong|em|span|div)\b", text, re.I):
        return text
    # A literal ``<br>`` inside a Markdown table is a cell line break, not a
    # document line break.  Shield it before BeautifulSoup sees surrounding
    # HTML so the table tokenizer remains responsible for that cell boundary.
    marker = "CTSTABLEHTMLBREAKTOKEN"
    lines = [
        re.sub(r"<br\s*/?>", marker, line, flags=re.IGNORECASE) if "|" in line else line
        for line in text.splitlines(keepends=True)
    ]
    return BeautifulSoup("".join(lines), "html.parser").get_text("\n").replace(marker, "<br>")


def _convert_non_table_html(lines: list[str], regions: list[TableRegion]) -> list[str]:
    """Convert inline HTML while keeping each detected table region lossless.

    HTML parsing is intentionally scoped to non-table segments.  Feeding a
    masked table through BeautifulSoup changes line boundaries and the old
    restoration code then indexed from the beginning of the document.  The
    result was duplicated headings and lost table rows whenever a table was
    preceded by body text.  Region boundaries are now the source of truth.
    """
    starts = {int(region.start): region for region in regions}
    output: list[str] = []
    index = 0
    while index < len(lines):
        region = starts.get(index)
        if region is not None:
            output.extend(lines[index : int(region.end)])
            index = int(region.end)
            continue
        next_start = min((start for start in starts if start > index), default=len(lines))
        output.extend(_html_to_text("\n".join(lines[index:next_start])).split("\n"))
        index = next_start
    return output


def _heading_type(markdown_level: int | None, line: str) -> TextBlockType:
    assessment = HeadingDetector().assess(line, markdown_level=markdown_level)
    return TextBlockType(f"heading_{min(3, assessment.level)}")


def _should_merge(
    previous: TextBlock,
    current: TextBlock,
    level: MergeLevel,
    previous_script_counts: Counter[Script] | None,
    tail: str,
    length: int,
) -> bool:
    protected = {
        TextBlockType.CODE,
        TextBlockType.TABLE,
        TextBlockType.LIST_ITEM,
        TextBlockType.ORDERED_LIST_ITEM,
        TextBlockType.QUOTE,
        TextBlockType.DISPLAY_MATH,
        TextBlockType.MATH_PARAGRAPH,
        TextBlockType.EQUATION_GROUP,
    }
    if (
        previous.protected
        or current.protected
        or previous.type in protected
        or current.type in protected
    ):
        return False
    if "#" in previous.text or "#" in current.text:
        return False
    if previous.type.value.startswith("heading") or current.type.value.startswith("heading"):
        return False
    a, b = previous.text, current.text
    if (
        not a
        or not b
        or is_sentence_complete(tail)
        or STEP.match(b)
        or REFERENCE.match(a)
        or REFERENCE.match(b)
    ):
        return False
    if tail.endswith(("，", "、", "：", ",", ":", "和", "与", "及", "或")):
        return True
    context = (
        ScriptContext.analyze(a + b)
        if previous_script_counts is None
        else ScriptContext.from_counts(previous_script_counts + script_counts(b))
    )
    if context.rtl_required or any(
        script.value in {"latin", "cyrillic", "devanagari", "hangul"}
        for script in context.dominant_scripts
    ):
        return True
    limit = {MergeLevel.CONSERVATIVE: 24, MergeLevel.STANDARD: 60, MergeLevel.AGGRESSIVE: 100}[
        level
    ]
    return length < limit and not STEP.match(a)


def _merge_fragments(blocks: list[TextBlock], level: MergeLevel) -> list[TextBlock]:
    """Accumulate fragments and their runs once, even for long soft-wrapped prose."""
    compact: list[TextBlock] = []
    i = 0
    while i < len(blocks):
        first = blocks[i]
        compact.append(first)
        i += 1
        start = i
        tail = first.text
        size = len(tail)
        counts: Counter[Script] | None = None
        pieces: list[str] = []
        runs: list[InlineRun] = []
        while i < len(blocks) and _should_merge(first, blocks[i], level, counts, tail, size):
            block = blocks[i]
            if counts is None:
                counts = script_counts(first.text)
            counts.update(script_counts(block.text))
            if needs_joining_space(tail, block.text):
                pieces.append(" ")
                runs.append(InlineRun(InlineRunType.TEXT, " "))
                size += 1
            pieces.append(block.text)
            size += len(block.text)
            tail = block.text
            runs.extend(block.runs)
            old_math = first.metadata.get("inline_math")
            new_math = block.metadata.get("inline_math")
            if isinstance(old_math, list) and isinstance(new_math, list):
                old_math.extend(new_math)
            i += 1
        if start == i:
            continue
        first.source_end = blocks[i - 1].source_end
        first.original_text = "\n".join(b.original_text for b in blocks[start - 1 : i])
        first.text += "".join(pieces)
        if first.metadata.get("inline_math"):
            first.runs.extend(runs)
        else:
            first.runs = [InlineRun(InlineRunType.TEXT, first.text)]
        first.modified = True
        first.reasons.append("fragment_linebreak")
    return compact


def _inline_runs(text: str, formulas: list[ProtectedMath]) -> list[InlineRun]:
    runs: list[InlineRun] = []
    cursor = 0
    for protected in formulas:
        source = protected.data.source_text
        index = text.find(source, cursor)
        if index < 0:
            continue
        if index > cursor:
            runs.append(InlineRun(InlineRunType.TEXT, text[cursor:index]))
        runs.append(InlineRun(InlineRunType.INLINE_MATH, source, protected.data))
        cursor = index + len(source)
    if cursor < len(text):
        runs.append(InlineRun(InlineRunType.TEXT, text[cursor:]))
    return runs or [InlineRun(InlineRunType.TEXT, text)]


def _promote_short_headings(blocks: list[TextBlock]) -> None:
    """Promote only lines with sufficient contextual structural evidence."""
    for index, block in enumerate(blocks):
        if block.type != TextBlockType.PARAGRAPH or not block.text:
            continue
        previous_blank = index == 0 or blocks[index - 1].type == TextBlockType.BLANK
        next_index = index + 1
        while next_index < len(blocks) and blocks[next_index].type == TextBlockType.BLANK:
            next_index += 1
        next_block = blocks[next_index] if next_index < len(blocks) else None
        next_is_content = next_block is not None and next_block.type in {
            TextBlockType.PARAGRAPH,
            TextBlockType.DISPLAY_MATH,
            TextBlockType.MATH_PARAGRAPH,
            TextBlockType.TABLE,
        }
        assessment = HeadingDetector().assess(
            block.text,
            previous_blank=previous_blank,
            next_is_content=next_is_content,
        )
        if assessment.is_heading:
            block.type = TextBlockType(f"heading_{min(3, assessment.level)}")
            block.reasons.append("heading_feature_score")
            block.metadata["heading_confidence"] = assessment.confidence
            block.metadata["heading_reasons"] = assessment.reasons


def _project_markdown(blocks: list[TextBlock], remove_markdown: bool) -> list[TextBlock]:
    """Restore source syntax only for text. Native renderers own list and quote styles."""
    result = []
    i = 0
    while i < len(blocks):
        block = blocks[i]
        i += 1
        if block.type != TextBlockType.CODE:
            prefix = block.metadata.get("markdown_prefix") if not remove_markdown else None
            result.append(
                replace(block, text=prefix + block.text) if isinstance(prefix, str) else block
            )
            continue
        group = block.metadata["code_block_id"]
        lines = [block.text]
        while i < len(blocks) and blocks[i].metadata.get("code_block_id") == group:
            lines.append(blocks[i].text)
            i += 1
        if (
            remove_markdown
            and len(lines) == 1
            and not re.search(r"[`$|*#~<>\\]|^\s*[-+>]", lines[0])
        ):
            result.append(block)
            continue
        fence = str(block.metadata["fence"])
        language = str(block.metadata["code_language"])
        result.append(replace(block, text="\n".join([fence + language, *lines, fence])))
    return result


def clean_text(text: str, options: CleanOptions | None = None) -> CleanResult:
    """Run deterministic block-aware cleaning without changing document meaning."""
    started = time.perf_counter()
    options = options or CleanOptions()
    original = text
    normalized = _normalize(text)
    source_lines = normalized.split("\n") if HTML_TABLE.search(normalized) else []
    html_regions = (
        [
            region
            for region in TableDetector().detect(source_lines)
            if region.source_type == TableSourceType.HTML
        ]
        if source_lines
        else []
    )
    text = (
        "\n".join(_convert_non_table_html(source_lines, html_regions))
        if html_regions
        else _html_to_text(normalized)
    )
    # Scan explicit formula spans before Markdown, emoji, punctuation, table,
    # list or whitespace processing. These stable source objects are bound to
    # the resulting AST after structural parsing.
    source_math_nodes = MathSpanScanner().scan(text) if options.detect_math else []
    math_protector = FormulaShield(options.normalize_math_spacing, options.math_output_mode)
    math_detector = MathDetector()
    markdown_cleaner = MarkdownCleaner()
    blocks: list[TextBlock] = []
    direct_changes: list[CleaningChange] = []
    markdown_count = emoji_count = separator_count = heading_count = links_processed = 0
    in_code = False
    code_block_id: int | None = None
    code_language = ""
    raw_lines = text.split("\n")
    regions = {r.start: r for r in TableDetector().detect(raw_lines)}
    cell_cleaner = TableCellCleaningPipeline()
    diagnostics: list[ResidualWarning] = []
    fence_marker = ""
    line_offsets: list[int] = []
    cursor_offset = 0
    for raw_line in raw_lines:
        line_offsets.append(cursor_offset)
        cursor_offset += len(raw_line) + 1
    position = 0
    while position < len(raw_lines):
        raw = raw_lines[position]
        line = raw.rstrip()
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker and (
            not in_code
            or (marker[1].startswith(fence_marker) and not line.strip()[len(marker[1]) :])
        ):
            if in_code:
                in_code = False
                code_block_id = None
                code_language = ""
            else:
                fence_marker = marker[1]
                in_code = True
                code_block_id = position
                fence = re.match(r"^\s*(?:`{3,}|~{3,})(?P<info>[^\s`]*)", line)
                code_language = fence.group("info") if fence else ""
            markdown_count += len(line.strip())
            position += 1
            continue
        if in_code:
            blocks.append(
                TextBlock(
                    TextBlockType.CODE,
                    raw,
                    raw,
                    position,
                    protected=True,
                    block_id=f"b{position}",
                    source_start=position,
                    source_end=position,
                    metadata={
                        "code_block_id": code_block_id,
                        "code_language": code_language,
                        "fence": fence_marker,
                    },
                )
            )
            position += 1
            continue
        region = regions.get(position)
        if region is not None:
            lines = raw_lines[position : region.end]
            source = "\n".join(lines)
            data_table = parse_table(
                lines, region.source_type.value, region=region, cleaner=cell_cleaner
            )
            if data_table is None or region.recovered:
                kind = "table:unresolved" if data_table is None else "table:inferred_divider"
                diagnostics.append(
                    ResidualWarning(
                        position + 1,
                        kind,
                        source[:120],
                        severity="warning" if data_table is None else "info",
                        block_id=f"b{position}",
                    )
                )
            blocks.append(
                TextBlock(
                    TextBlockType.TABLE if data_table else TextBlockType.PARAGRAPH,
                    source,
                    data_table.source if data_table else source,
                    position,
                    table=data_table,
                    protected=True,
                    block_id=f"b{position}",
                    source_start=position,
                    source_end=region.end - 1,
                    metadata={"table_source_type": region.source_type.value},
                    modified=region.recovered,
                    reasons=["table:inferred_divider"] if region.recovered else [],
                )
            )
            position = region.end
            continue
        if options.detect_math:
            stripped = line.strip()
            display_end: str | None = None
            content_start = ""
            environment = (
                math_detector.environment_start(stripped)
                if stripped.startswith(r"\begin{")
                else None
            )
            if stripped.startswith("$$"):
                display_end, content_start = "$$", stripped[2:]
            elif stripped.startswith(r"\["):
                display_end, content_start = r"\]", stripped[2:]
            if display_end is not None or environment is not None:
                collected = [raw]
                if (
                    display_end
                    and content_start.endswith(display_end)
                    and len(content_start) > len(display_end)
                ):
                    content = content_start[: -len(display_end)].strip()
                elif environment and math_detector.environment_ended(stripped, environment):
                    content = stripped
                else:
                    cursor = position + 1
                    closed = False
                    while cursor < len(raw_lines) and cursor - position < 1000:
                        if cursor in regions or raw_lines[cursor].lstrip().startswith(
                            ("```", "~~~", "# ")
                        ):
                            break
                        collected.append(raw_lines[cursor])
                        if (
                            display_end
                            and re.match(
                                rf".*{re.escape(display_end)}(?:\s*[（(]\d+[)）])?\s*$",
                                raw_lines[cursor],
                            )
                        ) or (
                            environment
                            and math_detector.environment_ended(raw_lines[cursor], environment)
                        ):
                            closed = True
                            break
                        cursor += 1
                    if not closed:
                        diagnostics.append(
                            ResidualWarning(
                                position + 1,
                                "math:unclosed_display",
                                raw[:120],
                                block_id=f"b{position}",
                            )
                        )
                        blocks.append(
                            TextBlock(
                                TextBlockType.PARAGRAPH,
                                raw,
                                raw,
                                position,
                                protected=True,
                                source_start=position,
                                source_end=position,
                                block_id=f"b{position}",
                            )
                        )
                        position += 1
                        continue
                    position = cursor
                    source = "\n".join(collected)
                    if display_end:
                        body = source.strip()[2:]
                        content = re.sub(
                            rf"{re.escape(display_end)}(?:\s*[（(]\d+[)）])?\s*$", "", body
                        ).strip()
                    else:
                        content = source.strip()
                source = "\n".join(collected)
                equation_match = re.search(r"[（(]\d+[)）]\s*$", source)
                equation_number = (
                    equation_match.group()
                    if equation_match and options.preserve_equation_numbers
                    else None
                )
                if equation_number and display_end:
                    content = re.sub(
                        rf"{re.escape(display_end)}\s*{re.escape(equation_number)}\s*$", "", content
                    ).strip()
                data = math_protector.display_data(
                    source, content, position - len(collected) + 1, position, equation_number
                )
                warnings = detect_math_warnings(source, f"b{position}", position + 1)
                data.warnings.extend(w.warning_type for w in warnings)
                if options.math_output_mode.value == "unicode":
                    rendered_math = MathNormalizer().to_unicode(data.normalized_text)
                elif source.strip().startswith("$$"):
                    rendered_math = f"$$\n{data.normalized_text}\n$$"
                elif source.strip().startswith(r"\["):
                    rendered_math = f"\\[\n{data.normalized_text}\n\\]"
                else:
                    rendered_math = source
                if data.equation_number:
                    rendered_math += f" {data.equation_number}"
                blocks.append(
                    TextBlock(
                        TextBlockType.DISPLAY_MATH,
                        source,
                        rendered_math,
                        position,
                        protected=True,
                        block_id=f"b{position}",
                        source_start=data.source_start,
                        source_end=data.source_end,
                        math=data,
                        warnings=list(data.warnings),
                    )
                )
                position += 1
                continue
            standalone = None if "`" in line or "://" in line else math_detector.detect_line(line)
            if standalone and standalone.display_mode.value == "block":
                normalized = (
                    MathNormalizer().normalize(standalone.content)
                    if options.normalize_math_spacing
                    else standalone.content
                )
                data = math_protector.display_data(
                    standalone.source,
                    normalized,
                    position,
                    position,
                    standalone.equation_number,
                )
                blocks.append(
                    TextBlock(
                        TextBlockType.MATH_PARAGRAPH,
                        raw,
                        normalized,
                        position,
                        protected=True,
                        block_id=f"b{position}",
                        source_start=position,
                        source_end=position,
                        math=data,
                    )
                )
                position += 1
                continue
        if markdown_cleaner.is_separator(line):
            if not options.remove_markdown:
                blocks.append(
                    TextBlock(
                        TextBlockType.HORIZONTAL_RULE,
                        raw,
                        line,
                        position,
                        protected=True,
                        block_id=f"b{position}",
                        source_start=position,
                        source_end=position,
                    )
                )
                position += 1
                continue
            separator_count += 1
            markdown_count += len(line.strip())
            direct_changes.append(
                CleaningChange(
                    "horizontal_rule",
                    "remove",
                    raw,
                    "",
                    (position, position),
                    f"b{position}",
                    1,
                    "horizontal_rule",
                )
            )
            position += 1
            continue
        literal = InlineLiterals(line)
        line = literal.mask(line, plain=options.remove_markdown)
        inline_math: list[ProtectedMath] = []
        if options.detect_math and options.protect_math:
            line, inline_math = math_protector.protect_inline(line, line_offsets[position])
        markdown_level: int | None = None
        parsed_markdown = None
        if options.remove_markdown:
            parsed_markdown = markdown_cleaner.clean(
                line,
                link_mode=LinkMode.TEXT_AND_URL if options.keep_link_url else options.link_mode,
                list_mode=options.list_mode,
            )
            line = parsed_markdown.text
            markdown_level = parsed_markdown.heading_level
            markdown_count += parsed_markdown.removed
            links_processed += parsed_markdown.links_processed
        quote_level = 0
        prefix = ""
        quote = re.match(r"^\s*(>+)\s*", line)
        if quote:
            quote_level = len(quote.group(1))
            if not options.remove_markdown:
                prefix = quote.group()
            line = line[quote.end() :]
            if options.remove_markdown:
                markdown_count += quote_level
        if options.remove_emoji and not line.isascii():
            before = line
            line = emoji.replace_emoji(line, replace="")
            emoji_count += len(before) - len(line)
        if options.remove_decorations:
            line = line.translate(str.maketrans("", "", DECORATIONS))
        list_match = LIST.match(line) if parsed_markdown is None else None
        list_level = parsed_markdown.list_level if parsed_markdown else None
        list_marker = parsed_markdown.list_marker if parsed_markdown else None
        ordered_index = parsed_markdown.ordered_index if parsed_markdown else None
        is_list = parsed_markdown.is_list if parsed_markdown else bool(list_match)
        if list_match:
            list_level = len(list_match.group("indent")) // 2
            list_marker = list_match.group("marker")
            ordered_index = marker_index(list_marker)
            if options.list_mode == ListMode.KEEP:
                prefix += list_match.group()
            line = line[list_match.end() :]
        line = re.sub(r"[ \t]+", " ", line).strip()
        if options.normalize_punctuation:
            line = re.sub(r"([!?！？。])\1+", r"\1", line)
            line = re.sub(r"(?<=[\u4e00-\u9fff]),(?=[\u4e00-\u9fff])", "，", line)
        line = literal.restore(math_protector.restore(line, inline_math))
        heading_assessment = HeadingDetector().assess(line, markdown_level=markdown_level)
        if not line:
            block_type = TextBlockType.BLANK
        elif quote_level:
            block_type = TextBlockType.QUOTE
        elif is_list:
            block_type = (
                TextBlockType.ORDERED_LIST_ITEM
                if ordered_index is not None
                else TextBlockType.LIST_ITEM
            )
        elif heading_assessment.is_heading:
            block_type = TextBlockType(f"heading_{min(3, heading_assessment.level)}")
            heading_count += 1
        else:
            block_type = TextBlockType.PARAGRAPH
        blocks.append(
            TextBlock(
                block_type,
                raw,
                line,
                position,
                markdown_level,
                list_level,
                raw != line,
                block_id=f"b{position}",
                source_start=position,
                source_end=position,
                protected=block_type in {TextBlockType.CODE, TextBlockType.TABLE},
                list_marker=list_marker,
                ordered_index=ordered_index,
                metadata={
                    "inline_math": [item.data for item in inline_math],
                    "heading_confidence": heading_assessment.confidence,
                    "heading_reasons": heading_assessment.reasons,
                },
                runs=_inline_runs(line, inline_math),
            )
        )
        if prefix:
            blocks[-1].metadata["markdown_prefix"] = prefix
            blocks[-1].modified = raw != prefix + line
        if blocks[-1].modified:
            if markdown_level:
                blocks[-1].reasons.append("markdown_heading")
            elif parsed_markdown and parsed_markdown.removed:
                blocks[-1].reasons.append("markdown_marker")
            elif raw.rstrip() != line:
                blocks[-1].reasons.append("whitespace_normalization")
        position += 1
    _promote_short_headings(blocks)
    if in_code and code_block_id is not None:
        diagnostics.append(
            ResidualWarning(
                code_block_id + 1,
                "code:unclosed_fence",
                raw_lines[code_block_id][:120],
                block_id=f"b{code_block_id}",
            )
        )
    pending_blank = 0
    previous_nonblank: TextBlock | None = None
    for block in blocks:
        if block.type == TextBlockType.BLANK:
            pending_blank += 1
            continue
        block.original_blank_lines_before = pending_blank
        if previous_nonblank is not None:
            previous_nonblank.original_blank_lines_after = pending_blank
        pending_blank = 0
        previous_nonblank = block
    ai_pattern_count = AIPatternCleaner().clean(blocks) if options.clean_instructional_labels else 0
    ai_pattern_count += URLCleaner().clean(blocks, options.independent_url_mode)
    original_count = len(blocks)
    if options.merge_fragments:
        blocks = _merge_fragments(blocks, options.merge_level)
    merged = original_count - len(blocks)
    # Keep a fenced group intact in the text projection. Re-import must
    # never interpret code as headings, equations or data rows.
    rendered_blocks = _project_markdown(blocks, options.remove_markdown)
    formatted = ParagraphFormatter().format(rendered_blocks)
    result_text = formatted.text
    if options.paragraph_break_mode.value == "compact":
        layout = ParagraphLayoutEngine().render(rendered_blocks, options.paragraph_break_mode)
        result_text = layout.text
        merged += layout.removed_breaks
    flagged = 0
    for source_math in source_math_nodes:
        if not source_math.warnings:
            continue
        number = bisect_right(line_offsets, source_math.source_start)
        flagged += 1
        diagnostics.append(
            ResidualWarning(
                number,
                f"math:{source_math.parse_status.value}",
                source_math.source_latex[:120],
                source_math.source_start - line_offsets[number - 1] + 1,
                block_id=f"b{number - 1}",
            )
        )
    residuals = diagnostics + detect_block_residuals(blocks, result_text)
    math_warnings = []
    for block in blocks:
        if block.type not in {TextBlockType.CODE, TextBlockType.TABLE}:
            math_warnings.extend(
                detect_math_warnings(block.original_text, block.block_id, block.position + 1)
            )
    residuals.extend(
        ResidualWarning(
            line=warning.line_number,
            kind=f"math:{warning.warning_type}",
            excerpt=warning.snippet,
            severity=warning.severity,
            suggestion=warning.suggestion,
            block_id=warning.block_id,
        )
        for warning in math_warnings
    )
    table_count = sum(block.table is not None for block in blocks)
    table_formula_count = sum(
        sum(
            run.type == InlineRunType.INLINE_MATH
            for cell in [
                *block.table.header_cells,
                *(cell for row in block.table.cell_rows for cell in row),
            ]
            for run in cell.runs
        )
        if block.table.header_cells or block.table.cell_rows
        else sum(
            len(math_detector.detect_inline(cell))
            for row in [block.table.headers, *block.table.rows]
            for cell in row
        )
        for block in blocks
        if block.table is not None
    )
    list_count = sum("list_item" in block.type.value for block in blocks)
    change_records = direct_changes + [
        CleaningChange(
            rule_id=block.reasons[-1] if block.reasons else "block_cleanup",
            change_type="remove" if not block.text else "replace",
            original_text=block.original_text[:120],
            cleaned_text=block.text[:120],
            source_range=(block.source_start, block.source_end),
            block_id=block.block_id,
            count=1,
            reason=block.reasons[-1] if block.reasons else "block_cleanup",
        )
        for block in blocks
        if block.modified and block.original_text != block.text
    ]
    # Report timings after AST construction and validation as well.
    stats = CleanStats(
        original_chars=len(original),
        result_chars=len(result_text),
        removed_chars=max(0, len(original) - len(result_text)),
        merged_linebreaks=merged,
        removed_emoji=emoji_count,
        removed_markdown=markdown_count,
        removed_separators=separator_count,
        removed_ai_patterns=ai_pattern_count,
        removed_blank_lines=formatted.removed_blank_lines,
        headings_detected=heading_count,
        residual_count=len(residuals),
        elapsed_ms=(time.perf_counter() - started) * 1000,
        tables_detected=table_count,
        tables_preserved=table_count,
        empty_table_columns_removed=sum(
            -item
            for block in blocks
            if block.table is not None
            for item in block.table.malformed_rows
            if item < 0
        ),
        list_items_detected=list_count,
        links_processed=links_processed,
        formulas_detected=sum(bool(block.math) for block in blocks)
        + sum(
            len(value) if isinstance((value := block.metadata.get("inline_math")), list) else 0
            for block in blocks
        )
        + table_formula_count,
        inline_formulas_detected=sum(
            len(value) if isinstance((value := block.metadata.get("inline_math")), list) else 0
            for block in blocks
        )
        + table_formula_count,
        display_formulas_detected=sum(block.math is not None for block in blocks),
        formulas_normalized=sum(
            bool(block.math and block.math.normalized_text != block.math.source_text)
            for block in blocks
        ),
        formula_warnings=len(math_warnings) + flagged,
        code_blocks_detected=sum(block.type == TextBlockType.CODE for block in blocks),
        complex_math_blocks_detected=sum(
            block.math is not None
            and (
                "\\begin{" in block.math.expression_source or "\\\\" in block.math.expression_source
            )
            for block in blocks
        ),
    )
    changes = [
        f"markdown_removed:{markdown_count}",
        f"emoji_removed:{emoji_count}",
        f"separators_removed:{separator_count}",
        f"ai_scaffolds_removed:{ai_pattern_count}",
        f"blank_lines_removed:{formatted.removed_blank_lines}",
        f"linebreaks_merged:{merged}",
        f"headings_detected:{heading_count}",
    ]
    result = CleanResult(result_text, blocks, stats, changes, residuals, change_records)
    # Late import avoids a cleaner/document-model cycle while making the same
    # protected table and formula objects available to preview and DOCX paths.
    from cleantext_studio.document.parser import DocumentParser
    from cleantext_studio.document.recovery import StructureRecoveryEngine
    from cleantext_studio.document.validator import StructuralValidator

    parser = DocumentParser()
    tree = StructureRecoveryEngine().recover(parser.parse_result(result))
    source_count, output_count = parser.bind_math_sources(tree, source_math_nodes)
    validation = StructuralValidator().validate(tree)
    result.document_tree = tree
    result.structure_report = StructureRecoveryEngine.report(tree)
    result.structure_report["validation_warnings"] = len(validation.warnings)
    result.structure_report["degraded_nodes"] = validation.degraded_nodes
    result.structure_report["source_math_nodes"] = source_count
    result.structure_report["output_math_nodes"] = output_count
    result.structure_report["dropped_math_nodes"] = max(0, source_count - output_count)
    result.structure_report["duplicated_math_nodes"] = max(0, output_count - source_count)
    stats.elapsed_ms = (time.perf_counter() - started) * 1000
    return result
