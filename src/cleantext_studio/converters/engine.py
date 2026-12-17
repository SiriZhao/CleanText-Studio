from __future__ import annotations

import html
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from urllib.parse import quote

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.ast import DocumentNode, DocumentTree, NodeType
from cleantext_studio.document.links import safe_hyperlink
from cleantext_studio.document.literals import CODE_SPAN
from cleantext_studio.exporters import export_docx_tree, export_txt
from cleantext_studio.exporters.files import atomic_output
from cleantext_studio.math.ast import FormulaNode
from cleantext_studio.math.delimiters import strip_formula_delimiters
from cleantext_studio.math.latex import to_latex
from cleantext_studio.models import (
    CleanOptions,
    IndependentURLMode,
    LinkMode,
    ListMode,
    MathOutputMode,
    MergeLevel,
    ParagraphBreakMode,
    ResidualWarning,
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
    residuals: list[ResidualWarning] = field(default_factory=list)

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
        if data is None:
            with value.open("rb") as stream:
                data = stream.read(8)
        payload = data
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


def _inline_code(value: str) -> str:
    width = max((len(m.group()) for m in re.finditer("`+", value)), default=0) + 1
    fence = "`" * width
    pad = " " if value.startswith(("`", " ")) or value.endswith(("`", " ")) else ""
    return f"{fence}{pad}{value}{pad}{fence}"


def _math_markdown(node: DocumentNode, *, standalone: bool = False) -> str:
    math = node.metadata.get("math")
    metadata = getattr(math, "metadata", {})
    value = getattr(math, "source_text", "") or node.normalized_text
    if metadata.get("source_format") == "omml":
        ast = metadata.get("ast")
        if not isinstance(ast, FormulaNode):
            return _inline_code(value)
        expression = to_latex(ast)
    else:
        delimited = strip_formula_delimiters(value)
        if not standalone and delimited.delimiter_type != "none":
            return value
        expression = delimited.expression_source
    if node.node_type == NodeType.MATH_BLOCK:
        return "$$\n" + expression + "\n$$" if standalone else "$$" + expression + "$$"
    return "$" + expression + "$"


def _inline_markdown(node: DocumentNode) -> str:
    if node.node_type == NodeType.TEXT_RUN:
        if node.metadata.get("code"):
            return _inline_code(node.normalized_text)
        value = _escape_markdown(node.normalized_text)
        if node.metadata.get("bold"):
            value = f"**{value}**"
        if node.metadata.get("italic"):
            value = f"*{value}*"
        return value
    if node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
        return _math_markdown(node)
    if node.node_type == NodeType.CODE_BLOCK:
        return _inline_code(node.normalized_text)
    if node.node_type == NodeType.TABLE_CELL:
        return "<br>".join(_inline_markdown(child) for child in node.children)
    if node.node_type == NodeType.LINK:
        text = "".join(_inline_markdown(child) for child in node.children) or node.normalized_text
        target = str(getattr(node, "target", ""))
        if not safe_hyperlink(target):
            return f"{text} ({_inline_code(target)})" if target else text
        target = quote(target, safe=":/?#@!$&'*+,;=%-._~")
        return f"[{text}]({target})"
    return "".join(_inline_markdown(child) for child in node.children)


def _inline_html(node: DocumentNode) -> str:
    if node.node_type == NodeType.TABLE:
        return "".join(_render_table(node, [], force_html=True))
    if node.node_type == NodeType.TABLE_CELL:
        return "<br>".join(_inline_html(child) for child in node.children)
    if node.node_type == NodeType.CODE_BLOCK or node.metadata.get("code"):
        return "<code>" + html.escape(node.normalized_text, quote=False) + "</code>"
    if node.node_type == NodeType.TEXT_RUN:
        value = html.escape(node.normalized_text, quote=False)
        if node.metadata.get("bold"):
            value = f"<strong>{value}</strong>"
        if node.metadata.get("italic"):
            value = f"<em>{value}</em>"
        return value
    if node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
        return html.escape(_math_markdown(node), quote=False)
    if node.node_type == NodeType.LINK:
        label = "".join(_inline_html(child) for child in node.children) or html.escape(
            node.normalized_text, quote=False
        )
        target = str(getattr(node, "target", ""))
        if not safe_hyperlink(target):
            return label
        href = html.escape(target, quote=True)
        return f'<a href="{href}" rel="noreferrer">{label}</a>'
    return "".join(_inline_html(child) for child in node.children)


def _node_text(node: DocumentNode) -> str:
    if node.node_type in {NodeType.TEXT_RUN, NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
        return node.normalized_text
    return "".join(_node_text(child) for child in node.children)


def _pipe_cell(cell: DocumentNode) -> str:
    value = _inline_markdown(cell).replace("\n", "<br>")
    # A pipe inside a code span is already protected by the table scanner.
    # Adding an escape here would write a literal backslash on the next DOCX export.
    pieces: list[str] = []
    cursor = 0
    for match in CODE_SPAN.finditer(value):
        pieces.extend((value[cursor:match.start()].replace("|", r"\|"), match[0]))
        cursor = match.end()
    pieces.append(value[cursor:].replace("|", r"\|"))
    return "".join(pieces)


def _render_table(node: DocumentNode, warnings: list[str], *, force_html: bool = False) -> list[str]:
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
    nested = any(
        block.node_type == NodeType.TABLE
        for row in rows for cell in row.children for block in cell.children
    )
    if merged or nested or force_html:
        if merged:
            warnings.append("Complex table merges exported as HTML table")
        if nested:
            warnings.append(f"{node.node_id}: nested_table_as_html")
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
    values = [[_pipe_cell(cell) for cell in row.children] for row in rows]
    width = max(len(row) for row in values)
    values = [row + [""] * (width - len(row)) for row in values]
    lines = ["| " + " | ".join(values[0]) + " |", "| " + " | ".join("---" for _ in range(width)) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in values[1:])
    return lines


def tree_to_markdown(
    tree: DocumentTree,
    warnings: list[str] | None = None,
    *,
    residuals: list[ResidualWarning] | None = None,
) -> str:
    warnings = warnings if warnings is not None else []
    lines: list[str] = []

    def collect(node: DocumentNode, line: int) -> None:
        for warning in node.warnings:
            kind = warning.partition(":")[0]
            warnings.append(f"{node.node_id}: {kind}")
            if residuals is not None:
                residuals.append(ResidualWarning(line, kind, "", block_id=node.node_id))
        for child in node.children:
            collect(child, child.source_range[0] + 1 if node is tree else line)

    collect(tree, 1)

    def visit(node: DocumentNode, prefix: str = "") -> None:
        if node.node_type == NodeType.HEADING:
            lines.append("#" * max(1, min(6, int(getattr(node, "level", 1)))) + " " + _inline_markdown(node))
        elif node.node_type == NodeType.PARAGRAPH:
            if len(node.children) == 1 and node.children[0].node_type == NodeType.MATH_BLOCK:
                lines.append(_math_markdown(node.children[0], standalone=True))
            else:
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
        elif node.node_type == NodeType.MATH_BLOCK:
            lines.append(_math_markdown(node, standalone=True))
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
        if source_format == ConversionFormat.MARKDOWN and target_format in {
            ConversionFormat.TEXT, ConversionFormat.DOCX
        }:
            cleaned = clean_text(text, _markdown_clean_options())
            return ConversionResult(
                source_format,
                target_format,
                cleaned.text if target_format == ConversionFormat.TEXT else None,
                warnings=[f"{w.kind}:{w.line}:{w.column}" for w in cleaned.residuals],
                stats={"tables": cleaned.stats.tables_detected, "formulas": cleaned.stats.formulas_detected},
                tree=cleaned.document_tree if isinstance(cleaned.document_tree, DocumentTree) else None,
                residuals=cleaned.residuals,
            )
        if source_format == ConversionFormat.TEXT and target_format == ConversionFormat.DOCX:
            markdown, warnings = txt_to_markdown(text, mode)
            converted = self.convert_text(markdown, ConversionFormat.MARKDOWN, ConversionFormat.DOCX, mode)
            converted.source_format = source_format
            converted.warnings[:0] = warnings
            return converted
        if target_format == ConversionFormat.TEXT:
            intermediate = self.convert_text(text, source_format, ConversionFormat.MARKDOWN, mode)
            return self.convert_text(intermediate.content or "", ConversionFormat.MARKDOWN, target_format, mode)
        raise ConversionError(f"Unsupported conversion path: {source_format} -> {target_format}")

    def read_markdown(self, source: Path) -> ConversionResult:
        """Import Word content without staging a plaintext copy on the filesystem."""
        source_format = detect_format(source)
        if source_format == ConversionFormat.DOC:
            with tempfile.TemporaryDirectory(prefix="cleantext-doc-") as temp:
                converted = Path(temp) / (source.stem + ".docx")
                self._convert_legacy_doc(source, converted)
                result = self.read_markdown(converted)
                result.source_format = source_format
                return result
        if source_format != ConversionFormat.DOCX:
            raise ConversionError("Word import requires DOCX or DOC")
        tree = DocxSourceAdapter().read_tree(source)
        warnings: list[str] = []
        residuals: list[ResidualWarning] = []
        markdown = tree_to_markdown(tree, warnings, residuals=residuals)
        return ConversionResult(
            source_format, ConversionFormat.MARKDOWN, markdown,
            warnings=warnings, tree=tree, residuals=residuals,
        )

    def convert_file(
        self,
        source: Path,
        target: Path,
        mode: ConversionMode = ConversionMode.FAITHFUL,
    ) -> ConversionResult:
        source_format = detect_format(source)
        target_format = detect_format(target)
        if source_format in {ConversionFormat.DOC, ConversionFormat.DOCX} and target_format in {
            ConversionFormat.MARKDOWN, ConversionFormat.TEXT
        }:
            imported = self.read_markdown(source)
            if target_format == ConversionFormat.MARKDOWN:
                return self._write_text_result(source_format, target_format, target, imported)
            result = self.convert_text(
                imported.content or "", ConversionFormat.MARKDOWN, ConversionFormat.TEXT, mode
            )
            result.warnings[:0] = imported.warnings
            result.residuals[:0] = imported.residuals
            return self._write_text_result(source_format, target_format, target, result)
        if source_format == ConversionFormat.DOC:
            with tempfile.TemporaryDirectory(prefix="cleantext-doc-") as temp:
                converted = Path(temp) / (source.stem + ".docx")
                self._convert_legacy_doc(source, converted)
                result = self.convert_file(converted, target, mode)
                result.source_format = ConversionFormat.DOC
                return result
        if source_format == ConversionFormat.DOCX:
            if target_format == ConversionFormat.DOCX:
                DocxSourceAdapter().read_tree(source)
                with atomic_output(target) as temporary:
                    shutil.copyfile(source, temporary)
                return ConversionResult(source_format, target_format, output_path=target)
            raise ConversionError(f"Unsupported conversion path: {source_format} -> {target_format}")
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
            export_txt(result.content or "", target, newline="\n")
            result.output_path = target
        return result

    @staticmethod
    def _write_text_result(source_format: ConversionFormat, target_format: ConversionFormat, target: Path, result: ConversionResult) -> ConversionResult:
        export_txt(result.content or "", target, newline="\n")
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
