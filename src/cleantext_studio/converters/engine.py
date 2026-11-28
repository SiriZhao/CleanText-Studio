from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from urllib.parse import urlsplit

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.ast import DocumentNode, DocumentTree, NodeType
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.models import (
    CleanOptions,
    IndependentURLMode,
    LinkMode,
    ListMode,
    MathOutputMode,
    MergeLevel,
    ParagraphBreakMode,
)


class ConversionFormat(StrEnum):
    MARKDOWN = "md"
    TEXT = "txt"
    DOCX = "docx"
    DOC = "doc"


class ConversionMode(StrEnum):
    FAITHFUL = "faithful"
    SMART = "smart"
    AGENT_READY = "agent-ready"


class ConversionError(ValueError):
    """A user-actionable conversion failure."""


class LegacyDocUnavailableError(ConversionError):
    """Raised when a real binary DOC needs LibreOffice but it is unavailable."""


@dataclass(slots=True)
class ConversionResult:
    source_format: ConversionFormat
    target_format: ConversionFormat
    content: str | None = None
    output_path: Path | None = None
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)
    tree: DocumentTree | None = None

    @property
    def lossy(self) -> bool:
        return bool(self.warnings)


def detect_format(path: Path | str, data: bytes | None = None) -> ConversionFormat:
    """Detect a supported format by extension and file signature."""
    value = Path(path)
    suffix = value.suffix.casefold()
    if suffix in {".md", ".markdown"}:
        return ConversionFormat.MARKDOWN
    if suffix == ".txt":
        return ConversionFormat.TEXT
    if suffix == ".docx":
        return ConversionFormat.DOCX
    if suffix == ".doc":
        payload = data if data is not None else value.read_bytes()[:8]
        if payload.startswith(bytes.fromhex("D0CF11E0A1B11AE1")):
            return ConversionFormat.DOC
        raise ConversionError("The .doc file is not an OLE Compound File binary document")
    raise ConversionError(f"Unsupported document format: {suffix or '<none>'}")


def _markdown_clean_options() -> CleanOptions:
    return CleanOptions(
        remove_markdown=True,
        remove_emoji=False,
        remove_decorations=False,
        merge_fragments=False,
        merge_level=MergeLevel.CONSERVATIVE,
        paragraph_break_mode=ParagraphBreakMode.PRESERVE_ALL,
        list_mode=ListMode.REMOVE_MARKERS,
        normalize_punctuation=False,
        keep_link_url=True,
        link_mode=LinkMode.TEXT_AND_URL,
        clean_instructional_labels=False,
        independent_url_mode=IndependentURLMode.PRESERVE,
        detect_math=True,
        protect_math=True,
        normalize_math_spacing=False,
        math_output_mode=MathOutputMode.PRESERVE,
    )


def _escape_markdown(value: str) -> str:
    return re.sub(r"([`*_{}\[\]<>])", r"\\\1", value)


def _inline_markdown(node: DocumentNode) -> str:
    if node.node_type == NodeType.TEXT_RUN:
        value = _escape_markdown(node.normalized_text)
        if node.metadata.get("bold"):
            value = f"**{value}**"
        if node.metadata.get("italic"):
            value = f"*{value}*"
        return value
    if node.node_type == NodeType.INLINE_MATH:
        math = node.metadata.get("math")
        value = getattr(math, "source_text", "") or node.normalized_text
        return value if any(token in value for token in ("$", "\\(", "\\[")) else f"${value}$"
    if node.node_type == NodeType.LINK:
        text = "".join(_inline_markdown(child) for child in node.children) or node.normalized_text
        target = str(getattr(node, "target", ""))
        if urlsplit(target).scheme.casefold() not in {"", "http", "https", "mailto"}:
            return f"{text} (`{target}`)"
        return f"[{text}]({target})"
    return "".join(_inline_markdown(child) for child in node.children)


def _inline_html(node: DocumentNode) -> str:
    if node.node_type == NodeType.TEXT_RUN:
        value = html.escape(node.normalized_text, quote=False)
        if node.metadata.get("bold"):
            value = f"<strong>{value}</strong>"
        if node.metadata.get("italic"):
            value = f"<em>{value}</em>"
        return value
    if node.node_type == NodeType.INLINE_MATH:
        math = node.metadata.get("math")
        value = getattr(math, "source_text", "") or node.normalized_text
        return html.escape(value, quote=False)
    if node.node_type == NodeType.LINK:
        label = "".join(_inline_html(child) for child in node.children) or html.escape(
            node.normalized_text, quote=False
        )
        target = str(getattr(node, "target", ""))
        if urlsplit(target).scheme.casefold() not in {"", "http", "https", "mailto"}:
            return label
        href = html.escape(target, quote=True)
        return f'<a href="{href}" rel="noreferrer">{label}</a>'
    return "".join(_inline_html(child) for child in node.children)


def _node_text(node: DocumentNode) -> str:
    if node.node_type in {NodeType.TEXT_RUN, NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
        return node.normalized_text
    return "".join(_node_text(child) for child in node.children)


def _render_table(node: DocumentNode, warnings: list[str]) -> list[str]:
    rows = [row for row in node.children if row.node_type == NodeType.TABLE_ROW]
    if not rows:
        return []
    merged = any(
        int(getattr(cell, "row_span", 1)) > 1
        or int(getattr(cell, "col_span", 1)) > 1
        or not bool(getattr(cell, "is_merge_anchor", True))
        for row in rows
        for cell in row.children
    )
    if merged:
        warnings.append("Complex table merges exported as HTML table")
        output = ["<table>"]
        for row_index, row in enumerate(rows):
            output.append("  <tr>")
            for cell in row.children:
                if not bool(getattr(cell, "is_merge_anchor", True)):
                    continue
                tag = "th" if row_index == 0 else "td"
                attrs = []
                row_span = getattr(cell, "row_span", 1)
                col_span = getattr(cell, "col_span", 1)
                if isinstance(row_span, int) and row_span > 1:
                    attrs.append(f'rowspan="{row_span}"')
                if isinstance(col_span, int) and col_span > 1:
                    attrs.append(f'colspan="{col_span}"')
                text = _inline_html(cell).replace("\n", "<br>")
                suffix = " " + " ".join(attrs) if attrs else ""
                output.append(f"    <{tag}{suffix}>{text}</{tag}>")
            output.append("  </tr>")
        output.append("</table>")
        return output
    values = [
        [
            _inline_markdown(cell).replace("|", r"\|").replace("\n", "<br>")
            for cell in row.children
        ]
        for row in rows
    ]
    width = max(len(row) for row in values)
    values = [row + [""] * (width - len(row)) for row in values]
    lines = ["| " + " | ".join(values[0]) + " |", "| " + " | ".join("---" for _ in range(width)) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in values[1:])
    return lines


def tree_to_markdown(tree: DocumentTree, warnings: list[str] | None = None) -> str:
    warnings = warnings if warnings is not None else []
    lines: list[str] = []

    def visit(node: DocumentNode, prefix: str = "") -> None:
        if node.node_type == NodeType.HEADING:
            lines.append("#" * max(1, min(6, int(getattr(node, "level", 1)))) + " " + _inline_markdown(node))
        elif node.node_type == NodeType.PARAGRAPH:
            lines.append(prefix + _inline_markdown(node))
        elif node.node_type == NodeType.QUOTE:
            lines.extend("> " + item for item in _inline_markdown(node).splitlines() or [""])
        elif node.node_type == NodeType.CODE_BLOCK:
            longest_fence = max(
                (len(match.group()) for match in re.finditer(r"`+", node.normalized_text)),
                default=0,
            )
            fence = "`" * max(3, longest_fence + 1)
            language = str(node.metadata.get("code_language", ""))
            lines.extend([f"{fence}{language}", node.normalized_text, fence])
        elif node.node_type == NodeType.LIST:
            for index, item in enumerate(node.children, start=1):
                list_level = item.metadata.get("list_level", 0)
                level = list_level if isinstance(list_level, int) else 0
                marker = f"{index}." if getattr(node, "ordered", False) else "-"
                content = _inline_markdown(item)
                lines.append("  " * level + marker + " " + content)
        elif node.node_type == NodeType.TABLE:
            lines.extend(_render_table(node, warnings))
        elif node.node_type == NodeType.HORIZONTAL_RULE:
            lines.append("---")
        elif node.node_type in {NodeType.MATH_BLOCK}:
            math = node.metadata.get("math")
            value = getattr(math, "source_text", "") or node.normalized_text
            lines.extend(["$$", value, "$$"])
        else:
            for child in node.children:
                visit(child, prefix)
        if node.node_type not in {NodeType.DOCUMENT, NodeType.LIST, NodeType.TABLE_ROW, NodeType.TABLE_CELL}:
            lines.append("")

    visit(tree)
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines) + ("\n" if lines else "")


def txt_to_markdown(text: str, mode: ConversionMode = ConversionMode.FAITHFUL) -> tuple[str, list[str]]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if mode == ConversionMode.FAITHFUL:
        return normalized, []
    warnings: list[str] = []
    lines = normalized.split("\n")
    output: list[str] = []
    in_code = False
    for line_index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            output.append(line)
            continue
        if in_code or not stripped:
            output.append(line)
            continue
        if re.fullmatch(r"[-*_](?:\s*[-*_]){2,}", stripped):
            output.append("---")
            continue
        numbered = re.match(r"^(\d+(?:\.\d+)*)([.)、])\s+(.+)$", stripped)
        if numbered:
            number, marker, title = numbered.groups()
            previous = (
                re.match(r"^(\d+)[.)]\s+", lines[line_index - 1].strip())
                if line_index > 0
                else None
            )
            following = (
                re.match(r"^(\d+)[.)]\s+", lines[line_index + 1].strip())
                if line_index + 1 < len(lines)
                else None
            )
            continues_list = number.isdigit() and marker in {".", ")"} and (
                (previous is not None and int(previous.group(1)) + 1 == int(number))
                or (following is not None and int(number) + 1 == int(following.group(1)))
            )
            if continues_list:
                output.append(f"{number}{marker} {title}")
                continue
            if len(title) <= 100 and not title.endswith(("。", ".", "!", "！", "?", "？")):
                level = number.count(".") + 1
                output.append("#" * min(level, 6) + " " + title)
                continue
        bullet = re.match(r"^([-+*•])\s+(.+)$", stripped)
        if bullet:
            output.append("- " + bullet.group(2))
            continue
        if "\t" in line:
            cells = [cell.strip() for cell in line.split("\t")]
            output.append("| " + " | ".join(cells) + " |")
            if len(output) == 1 or not output[-2].startswith("|"):
                output.append("| " + " | ".join("---" for _ in cells) + " |")
            continue
        output.append(line)
    if mode == ConversionMode.AGENT_READY:
        warnings.append("Agent-ready preset applies deterministic structure recognition only")
    return "\n".join(output), warnings


class DocumentConverter:
    """Convert supported formats through one semantic conversion boundary."""

    def convert_text(
        self,
        text: str,
        source_format: ConversionFormat,
        target_format: ConversionFormat,
        mode: ConversionMode = ConversionMode.FAITHFUL,
    ) -> ConversionResult:
        warnings: list[str] = []
        if source_format == target_format:
            return ConversionResult(source_format, target_format, text)
        if source_format == ConversionFormat.TEXT and target_format == ConversionFormat.MARKDOWN:
            value, warnings = txt_to_markdown(text, mode)
            return ConversionResult(source_format, target_format, value, warnings=warnings)
        if source_format == ConversionFormat.MARKDOWN and target_format == ConversionFormat.TEXT:
            cleaned = clean_text(text, _markdown_clean_options())
            return ConversionResult(source_format, target_format, cleaned.text, warnings=[w.excerpt for w in cleaned.residuals], stats={"tables": cleaned.stats.tables_detected, "formulas": cleaned.stats.formulas_detected})
        if source_format == ConversionFormat.TEXT and target_format == ConversionFormat.DOCX:
            markdown, warnings = txt_to_markdown(text, mode)
            converted = self.convert_text(markdown, ConversionFormat.MARKDOWN, ConversionFormat.DOCX, mode)
            converted.warnings[:0] = warnings
            return converted
        if source_format == ConversionFormat.MARKDOWN and target_format == ConversionFormat.DOCX:
            cleaned = clean_text(text, _markdown_clean_options())
            result = ConversionResult(source_format, target_format, warnings=[w.excerpt for w in cleaned.residuals], stats={"tables": cleaned.stats.tables_detected, "formulas": cleaned.stats.formulas_detected}, tree=cleaned.document_tree if isinstance(cleaned.document_tree, DocumentTree) else None)
            return result
        if target_format == ConversionFormat.TEXT:
            intermediate = self.convert_text(text, source_format, ConversionFormat.MARKDOWN, mode)
            return self.convert_text(intermediate.content or "", ConversionFormat.MARKDOWN, target_format, mode)
        raise ConversionError(f"Unsupported conversion path: {source_format} -> {target_format}")

    def convert_file(
        self,
        source: Path,
        target: Path,
        mode: ConversionMode = ConversionMode.FAITHFUL,
    ) -> ConversionResult:
        source_format = detect_format(source)
        target_format = detect_format(target)
        if source_format == ConversionFormat.DOC:
            with tempfile.TemporaryDirectory(prefix="cleantext-doc-", dir=str(source.parent)) as temp:
                converted = Path(temp) / (source.stem + ".docx")
                self._convert_legacy_doc(source, converted)
                result = self.convert_file(converted, target, mode)
                result.source_format = ConversionFormat.DOC
                return result
        if source_format == ConversionFormat.DOCX:
            tree = DocxSourceAdapter().read_tree(source)
            if target_format == ConversionFormat.MARKDOWN:
                warnings: list[str] = []
                content = tree_to_markdown(tree, warnings)
                target.write_text(content, encoding="utf-8", newline="\n")
                return ConversionResult(source_format, target_format, content, target, warnings)
            if target_format == ConversionFormat.TEXT:
                markdown = tree_to_markdown(tree, [])
                return self._write_text_result(source_format, target_format, target, self.convert_text(markdown, ConversionFormat.MARKDOWN, ConversionFormat.TEXT, mode))
            if target_format == ConversionFormat.DOCX:
                shutil.copy2(source, target)
                return ConversionResult(source_format, target_format, output_path=target)
        text = source.read_text(encoding="utf-8-sig")
        result = self.convert_text(text, source_format, target_format, mode)
        if target_format == ConversionFormat.DOCX:
            output_tree = result.tree
            if output_tree is None:
                markdown = result.content or ""
                candidate_tree = clean_text(markdown, _markdown_clean_options()).document_tree
                if isinstance(candidate_tree, DocumentTree):
                    output_tree = candidate_tree
            if not isinstance(output_tree, DocumentTree):
                raise ConversionError("Unable to construct a document tree for DOCX export")
            export_docx_tree(output_tree, target)
            result.output_path = target
            result.content = None
        else:
            target.write_text(result.content or "", encoding="utf-8", newline="\n")
            result.output_path = target
        return result

    @staticmethod
    def _write_text_result(source_format: ConversionFormat, target_format: ConversionFormat, target: Path, result: ConversionResult) -> ConversionResult:
        target.write_text(result.content or "", encoding="utf-8", newline="\n")
        result.source_format = source_format
        result.target_format = target_format
        result.output_path = target
        return result

    @staticmethod
    def _convert_legacy_doc(source: Path, target: Path) -> None:
        executable = shutil.which("soffice") or shutil.which("libreoffice")
        if executable is None:
            raise LegacyDocUnavailableError("A real .doc file requires LibreOffice (soffice) for local conversion")
        result = subprocess.run(
            [executable, "--headless", "--convert-to", "docx", "--outdir", str(target.parent), str(source)],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        generated = target.parent / (source.stem + ".docx")
        if result.returncode or not generated.exists():
            detail = (result.stderr or result.stdout).strip()
            raise ConversionError(f"LibreOffice could not convert the DOC file{': ' + detail if detail else ''}")
        if generated != target:
            generated.replace(target)
