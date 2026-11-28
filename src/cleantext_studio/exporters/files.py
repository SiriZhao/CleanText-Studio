from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.document import Document as DocumentType
from docx.enum.section import WD_ORIENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.table import Table, _Cell

from cleantext_studio.cleaners.tables import TableWidthPlanner
from cleantext_studio.document.ast import DocumentNode, DocumentTree, NodeType
from cleantext_studio.document.parser import DocumentParser
from cleantext_studio.document.scripts import Script, ScriptContext
from cleantext_studio.math import OMMLConversionResult, OMMLConverter
from cleantext_studio.math.ast import FormulaNode
from cleantext_studio.models import (
    DocumentTemplate,
    InlineRun,
    InlineRunType,
    MathExportMode,
    TableCellData,
    TextBlock,
    TextBlockType,
)


@dataclass(slots=True, frozen=True)
class DocumentExportQuality:
    level: str
    native_formulas: int
    fallback_formulas: int
    tables: int
    markdown_residuals: int
    empty_columns_removed: int


def evaluate_export_quality(blocks: list[TextBlock], renderer: DocxRenderer) -> DocumentExportQuality:
    """Report real renderer outcomes instead of counting formula fallback as success."""
    tables = sum(block.table is not None for block in blocks)
    residuals = sum("markdown" in warning for block in blocks for warning in block.warnings)
    removed = sum(
        -item
        for block in blocks
        if block.table is not None
        for item in block.table.malformed_rows
        if item < 0
    )
    level = "优秀" if not renderer.formulas_as_text and not residuals else "良好"
    if renderer.formulas_as_text and renderer.formulas_as_omml == 0:
        level = "需要检查"
    return DocumentExportQuality(
        level,
        renderer.formulas_as_omml,
        renderer.formulas_as_text,
        tables,
        residuals,
        removed,
    )


def export_txt(text: str, path: Path, encoding: str = "utf-8", newline: str = "\r\n") -> None:
    data = text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", newline)
    path.write_text(data, encoding=encoding, newline="")


def _font(run: object, name: str, size: float, bold: bool = False) -> None:
    text = str(getattr(run, "text", ""))
    context = ScriptContext.analyze(text)
    scripts = set(context.dominant_scripts)
    latin = "Aptos"
    east_asia = name if scripts & {Script.HAN, Script.HIRAGANA, Script.KATAKANA, Script.HANGUL} else "Microsoft YaHei"
    complex_script = "Nirmala UI" if Script.DEVANAGARI in scripts else "Arial"
    run.font.name = latin  # type: ignore[attr-defined]
    run.font.size = Pt(size)  # type: ignore[attr-defined]
    run.font.bold = bold  # type: ignore[attr-defined]
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()  # type: ignore[attr-defined]
    fonts.set(qn("w:ascii"), latin)
    fonts.set(qn("w:hAnsi"), latin)
    fonts.set(qn("w:eastAsia"), east_asia)
    fonts.set(qn("w:cs"), complex_script)
    if context.rtl_required:
        rtl = OxmlElement("w:rtl")
        run._element.get_or_add_rPr().append(rtl)  # type: ignore[attr-defined]


def _paragraph_direction(paragraph: object, text: str) -> None:
    if not ScriptContext.analyze(text).rtl_required:
        return
    properties = paragraph._p.get_or_add_pPr()  # type: ignore[attr-defined]
    if properties.find(qn("w:bidi")) is None:
        properties.append(OxmlElement("w:bidi"))
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT  # type: ignore[attr-defined]


class DocxRenderer:
    """Render structured cleaning blocks into native Word elements."""

    def __init__(
        self,
        template: DocumentTemplate | None = None,
        math_export_mode: MathExportMode = MathExportMode.WORD_OMML,
    ) -> None:
        self.template = template or DocumentTemplate(
            title_size=22, body_size=12, line_spacing=1.5, first_line_chars=2, margin_cm=2.54
        )
        self.math_converter = OMMLConverter()
        self.math_export_mode = math_export_mode
        self.formulas_as_omml = 0
        self.formulas_as_text = 0
        self.math_node_ids: list[str] = []

    def render(self, blocks: list[TextBlock]) -> DocumentType:
        return self.render_tree(DocumentParser().parse_blocks(blocks))

    def render_tree(self, tree: DocumentTree) -> DocumentType:
        """Render the saved document tree without reparsing Markdown or formulas."""
        doc = Document()
        section = doc.sections[0]
        if any(
            node.node_type == NodeType.TABLE
            and self._table_columns(node) >= 7
            for node in tree.children
        ):
            section.orientation = WD_ORIENT.LANDSCAPE
            section.page_width, section.page_height = section.page_height, section.page_width
        margin = Cm(self.template.margin_cm)
        section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = (
            margin
        )
        for node in tree.children:
            self._tree_node(doc, node)
        self._header_footer(doc)
        return doc

    @staticmethod
    def _table_columns(node: DocumentNode) -> int:
        legacy = node.metadata.get("table")
        if legacy is not None:
            column_count = getattr(legacy, "column_count", 0)
            if isinstance(column_count, int):
                return column_count
        return max(
            (
                max(
                    int(getattr(cell, "column", index))
                    + max(1, int(getattr(cell, "col_span", 1)))
                    for index, cell in enumerate(row.children)
                )
                for row in node.children
            ),
            default=0,
        )

    def _tree_node(
        self, doc: DocumentType, node: DocumentNode, list_ordered: bool | None = None
    ) -> None:
        if node.node_type == NodeType.LIST:
            for child in node.children:
                self._tree_node(doc, child, bool(getattr(node, "ordered", False)))
            return
        if node.node_type == NodeType.TABLE:
            self._ast_table(doc, node)
            return
        if node.node_type == NodeType.MATH_BLOCK:
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            self._ast_inline(paragraph, [node])
            return
        if node.node_type == NodeType.CODE_BLOCK:
            language = str(node.metadata.get("code_language", "")).strip()
            style_name = f"Code: {language}" if language else "Code"
            try:
                code_style = doc.styles[style_name]
            except KeyError:
                code_style = doc.styles.add_style(style_name, WD_STYLE_TYPE.PARAGRAPH)
                code_style.base_style = doc.styles["No Spacing"]
                code_style.font.name = "Consolas"
                code_style.font.size = Pt(10)
            paragraph = doc.add_paragraph(style=code_style)
            paragraph.paragraph_format.left_indent = Cm(0.5)
            paragraph.paragraph_format.keep_together = True
            run = paragraph.add_run(node.normalized_text)
            run.font.name = "Consolas"
            run.font.size = Pt(10)
            return
        block = node.metadata.get("legacy_block")
        if isinstance(block, TextBlock):
            if block.type == TextBlockType.TABLE and block.table:
                self._table(doc, block)
            elif block.math is not None:
                self._math_paragraph(doc, block)
            else:
                self._paragraph(doc, block)
            return
        if node.node_type in {
            NodeType.HEADING,
            NodeType.PARAGRAPH,
            NodeType.LIST_ITEM,
            NodeType.QUOTE,
        }:
            style: str | None = None
            if node.node_type == NodeType.HEADING:
                style = f"Heading {min(9, max(1, int(getattr(node, 'level', 1))))}"
            elif node.node_type == NodeType.LIST_ITEM:
                style = "List Number" if list_ordered else "List Bullet"
            elif node.node_type == NodeType.QUOTE:
                style = "Quote"
            paragraph = doc.add_paragraph(style=style)
            self._ast_inline(paragraph, node.children)
            _paragraph_direction(paragraph, node.normalized_text)
            return
        for child in node.children:
            self._tree_node(doc, child)

    def _ast_inline(self, paragraph: object, nodes: list[DocumentNode]) -> None:
        for node in nodes:
            if node.node_type == NodeType.TEXT_RUN:
                run = paragraph.add_run(node.normalized_text)  # type: ignore[attr-defined]
                _font(
                    run,
                    self.template.body_font,
                    self.template.body_size,
                    bool(node.metadata.get("bold")),
                )
                run.font.italic = bool(node.metadata.get("italic"))
            elif node.node_type == NodeType.INLINE_MATH:
                formula = node.metadata.get("math")
                if formula is None:
                    continue
                self._record_math_node(formula)
                expression = getattr(formula, "expression_source", "") or node.normalized_text
                result = self._convert_formula(formula, expression)
                if result.converted and result.element is not None:
                    paragraph._p.append(result.element)  # type: ignore[attr-defined]
                    self.formulas_as_omml += 1
                else:
                    run = paragraph.add_run(result.fallback_text)  # type: ignore[attr-defined]
                    _font(run, "Cambria Math", self.template.body_size)
                    self.formulas_as_text += 1
            elif node.node_type == NodeType.MATH_BLOCK:
                formula = node.metadata.get("math")
                if formula is not None:
                    self._record_math_node(formula)
                expression = getattr(formula, "expression_source", "") or node.normalized_text
                result = self._convert_formula(formula, expression, display=True)
                if result.converted and result.element is not None:
                    paragraph._p.append(result.element)  # type: ignore[attr-defined]
                    self.formulas_as_omml += 1
                else:
                    run = paragraph.add_run(result.fallback_text)  # type: ignore[attr-defined]
                    _font(run, "Cambria Math", self.template.body_size)
                    self.formulas_as_text += 1
            elif node.node_type == NodeType.LINK:
                self._hyperlink(paragraph, node)
            else:
                self._ast_inline(paragraph, node.children)

    def _hyperlink(self, paragraph: object, node: DocumentNode) -> None:
        target = str(getattr(node, "target", ""))
        text = "".join(child.normalized_text for child in node.children) or node.normalized_text
        if not target:
            run = paragraph.add_run(text)  # type: ignore[attr-defined]
            _font(run, self.template.body_font, self.template.body_size)
            return
        relationship = paragraph.part.relate_to(  # type: ignore[attr-defined]
            target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True
        )
        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), relationship)
        run_element = OxmlElement("w:r")
        text_element = OxmlElement("w:t")
        text_element.text = text
        run_element.append(text_element)
        hyperlink.append(run_element)
        paragraph._p.append(hyperlink)  # type: ignore[attr-defined]

    def _ast_table(self, doc: DocumentType, node: DocumentNode) -> None:
        rows = node.children
        if not rows:
            return
        columns = max(
            (
                max(
                    (
                        int(getattr(cell, "column", index))
                        + max(1, int(getattr(cell, "col_span", 1)))
                        for index, cell in enumerate(row.children)
                    ),
                    default=0,
                )
                for row in rows
            ),
            default=0,
        )
        if columns == 0:
            return
        table: Table = doc.add_table(rows=len(rows), cols=columns)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for row_index, row in enumerate(rows):
            row_element = table.rows[row_index]._tr
            physical_nodes = [
                cell_node
                for cell_node in row.children
                if not (
                    bool(getattr(cell_node, "is_merge_continuation", False))
                    and getattr(cell_node, "merge_origin", None) is not None
                    and getattr(cell_node, "merge_origin", (0, 0))[0] == row_index
                )
            ]
            while len(row_element.tc_lst) > len(physical_nodes):
                row_element.remove(row_element.tc_lst[-1])
            for physical_index, cell_node in enumerate(physical_nodes):
                tc = row_element.tc_lst[physical_index]
                self._ast_cell(_Cell(tc, table), cell_node)
        self._apply_table_spans(table, rows)
        if rows:
            table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))

    def _ast_cell(self, cell: _Cell, cell_node: DocumentNode) -> None:
        cell.text = ""
        for paragraph_index, paragraph_node in enumerate(cell_node.children):
            paragraph = cell.paragraphs[0] if paragraph_index == 0 else cell.add_paragraph()
            self._ast_inline(paragraph, paragraph_node.children or [paragraph_node])
            _paragraph_direction(paragraph, paragraph_node.normalized_text)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    @staticmethod
    def _apply_table_spans(table: Table, rows: list[DocumentNode]) -> None:
        for row_index, row in enumerate(rows):
            row_element = table.rows[row_index]._tr
            physical_nodes = [
                cell_node
                for cell_node in row.children
                if not (
                    bool(getattr(cell_node, "is_merge_continuation", False))
                    and getattr(cell_node, "merge_origin", None) is not None
                    and getattr(cell_node, "merge_origin", (0, 0))[0] == row_index
                )
            ]
            for physical_index, cell_node in enumerate(physical_nodes):
                if not bool(getattr(cell_node, "is_merge_anchor", True)):
                    continue
                col_span = int(getattr(cell_node, "col_span", 1))
                row_span = int(getattr(cell_node, "row_span", 1))
                tc = row_element.tc_lst[physical_index]
                cell_properties = tc.get_or_add_tcPr()
                if col_span > 1:
                    grid_span = OxmlElement("w:gridSpan")
                    grid_span.set(qn("w:val"), str(col_span))
                    cell_properties.append(grid_span)
                if row_span > 1:
                    restart = OxmlElement("w:vMerge")
                    restart.set(qn("w:val"), "restart")
                    cell_properties.append(restart)
                    for rr in range(row_index + 1, row_index + row_span):
                        if rr >= len(rows):
                            continue
                        continuation_node = next(
                            (
                                child
                                for child in rows[rr].children
                                if not bool(getattr(child, "is_merge_anchor", True))
                                and int(getattr(child, "column", 0)) == int(getattr(cell_node, "column", 0))
                            ),
                            None,
                        )
                        if continuation_node is None:
                            continue
                        next_physical_index = next(
                            (
                                index
                                for index, child in enumerate(
                                    child
                                    for child in rows[rr].children
                                    if not (
                                        bool(getattr(child, "is_merge_continuation", False))
                                        and getattr(child, "merge_origin", None) is not None
                                        and getattr(child, "merge_origin", (0, 0))[0] == rr
                                    )
                                )
                                if child is continuation_node
                            ),
                            int(getattr(cell_node, "column", 0)),
                        )
                        next_tc = table.rows[rr]._tr.tc_lst[next_physical_index]
                        next_tc.get_or_add_tcPr().append(OxmlElement("w:vMerge"))

    def _paragraph(self, doc: DocumentType, block: TextBlock) -> None:
        heading_styles = {
            TextBlockType.TITLE: "Title",
            TextBlockType.HEADING_1: "Heading 1",
            TextBlockType.HEADING_2: "Heading 2",
            TextBlockType.HEADING_3: "Heading 3",
        }
        style = heading_styles.get(block.type)
        if block.type == TextBlockType.LIST_ITEM:
            style = "List Bullet"
        if block.type == TextBlockType.ORDERED_LIST_ITEM:
            style = "List Number"
        if block.type == TextBlockType.QUOTE:
            style = "Quote"
        paragraph = doc.add_paragraph(style=style)
        text = (
            block.text[2:]
            if block.type == TextBlockType.LIST_ITEM and block.text.startswith("• ")
            else block.text
        )
        runs = block.runs
        if block.type == TextBlockType.ORDERED_LIST_ITEM and block.list_marker:
            # Word owns ordered-list markers. Keeping the Markdown marker in
            # the run text creates duplicate labels such as "1. 1.".
            marker = block.list_marker
            if text.startswith(marker):
                text = text[len(marker) :].lstrip()
                runs = self._strip_run_prefix(runs, marker)
        if runs and any(item.type == InlineRunType.INLINE_MATH for item in runs):
            self._inline_runs(paragraph, runs)
            run = None
        else:
            run = paragraph.add_run(text)
        is_heading = block.type in heading_styles
        if run is not None:
            _font(
                run,
                self.template.title_font if is_heading else self.template.body_font,
                self.template.title_size if is_heading else self.template.body_size,
                is_heading,
            )
        paragraph.paragraph_format.line_spacing = self.template.line_spacing
        _paragraph_direction(paragraph, text)
        if is_heading:
            paragraph.paragraph_format.keep_with_next = True
        elif block.type == TextBlockType.PARAGRAPH:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.first_line_indent = Pt(
                self.template.body_size * self.template.first_line_chars
            )

    @staticmethod
    def _strip_run_prefix(runs: list[InlineRun], marker: str) -> list[InlineRun]:
        remaining = marker
        output: list[InlineRun] = []
        for item in runs:
            if remaining and item.type == InlineRunType.TEXT and item.text.startswith(remaining):
                text = item.text[len(remaining) :].lstrip()
                remaining = ""
                if text:
                    output.append(InlineRun(item.type, text, item.math))
            else:
                output.append(item)
        return output

    def _math_paragraph(self, doc: DocumentType, block: TextBlock) -> None:
        assert block.math is not None
        self._record_math_node(block.math)
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_together = True
        expression = block.math.expression_source or block.math.normalized_text
        result = self._convert_formula(block.math, expression, display=True)
        if self.math_export_mode != MathExportMode.WORD_OMML:
            result.converted = False
        if result.converted and result.element is not None:
            paragraph._p.append(result.element)
            self.formulas_as_omml += 1
        else:
            run = paragraph.add_run(result.fallback_text)
            _font(run, "Cambria Math", self.template.body_size)
            self.formulas_as_text += 1
        if block.math.equation_number:
            paragraph.add_run(f"  {block.math.equation_number}")

    def _inline_runs(self, paragraph: object, runs: list[InlineRun]) -> None:
        for item in runs:
            if item.type != InlineRunType.INLINE_MATH:
                run = paragraph.add_run(item.text)  # type: ignore[attr-defined]
                _font(run, self.template.body_font, self.template.body_size)
                continue
            formula = item.math
            assert formula is not None
            self._record_math_node(formula)
            expression = formula.expression_source or formula.normalized_text
            result = self._convert_formula(formula, expression)
            if self.math_export_mode != MathExportMode.WORD_OMML:
                result.converted = False
            if result.converted and result.element is not None:
                paragraph._p.append(result.element)  # type: ignore[attr-defined]
                self.formulas_as_omml += 1
                formula.conversion_status = "native_omml"
            else:
                run = paragraph.add_run(result.fallback_text)  # type: ignore[attr-defined]
                _font(run, "Cambria Math", self.template.body_size)
                self.formulas_as_text += 1
                formula.conversion_status = "unicode_fallback"

    def _table(self, doc: DocumentType, block: TextBlock) -> None:
        assert block.table is not None
        data = block.table
        table = doc.add_table(rows=1, cols=len(data.headers))
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for column, _value in enumerate(data.headers):
            self._cell(table.rows[0].cells[column], data.cell_at(0, column, header=True), True)
        for row_index, row_data in enumerate(data.rows):
            cells = table.add_row().cells
            for column, _value in enumerate(row_data):
                self._cell(cells[column], data.cell_at(row_index, column), False)
        section = doc.sections[0]
        page_width = section.page_width or Cm(21)
        left_margin = section.left_margin or Cm(self.template.margin_cm)
        right_margin = section.right_margin or Cm(self.template.margin_cm)
        available_width = page_width - left_margin - right_margin
        for column, ratio in enumerate(TableWidthPlanner().proportions(data)):
            width = available_width * ratio
            for row in table.rows:
                row.cells[column].width = width
        table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))

    def _cell(self, cell: object, data: TableCellData, bold: bool) -> None:
        cell.text = ""  # type: ignore[attr-defined]
        cell_properties = cell._tc.get_or_add_tcPr()  # type: ignore[attr-defined]
        margins = OxmlElement("w:tcMar")
        for edge in ("top", "left", "bottom", "right"):
            margin = OxmlElement(f"w:{edge}")
            margin.set(qn("w:w"), "72")
            margin.set(qn("w:type"), "dxa")
            margins.append(margin)
        cell_properties.append(margins)
        paragraph = cell.paragraphs[0]  # type: ignore[attr-defined]
        _paragraph_direction(paragraph, data.text)
        runs = data.runs or [InlineRun(InlineRunType.TEXT, data.text)]
        for item in runs:
            if item.type == InlineRunType.INLINE_MATH and item.math is not None:
                self._cell_runs(paragraph, [item], bold)
                continue
            parts = item.text.split("\n")
            for index, part in enumerate(parts):
                if part:
                    self._cell_runs(paragraph, [InlineRun(item.type, part, item.math)], bold)
                if index < len(parts) - 1:
                    paragraph = cell.add_paragraph()  # type: ignore[attr-defined]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER  # type: ignore[attr-defined]

    def _cell_runs(self, paragraph: object, runs: list[InlineRun], bold: bool) -> None:
        for item in runs:
            if item.type != InlineRunType.INLINE_MATH or item.math is None:
                run = paragraph.add_run(item.text)  # type: ignore[attr-defined]
                _font(run, self.template.body_font, self.template.body_size, bold)
                continue
            expression = item.math.expression_source or item.math.normalized_text
            result = self._convert_formula(item.math, expression)
            self._record_math_node(item.math)
            if self.math_export_mode != MathExportMode.WORD_OMML:
                result.converted = False
            if result.converted and result.element is not None:
                paragraph._p.append(result.element)  # type: ignore[attr-defined]
                self.formulas_as_omml += 1
                item.math.conversion_status = "native_omml"
            else:
                run = paragraph.add_run(result.fallback_text)  # type: ignore[attr-defined]
                _font(run, "Cambria Math", self.template.body_size, bold)
                self.formulas_as_text += 1
                item.math.conversion_status = "fallback"

    def _record_math_node(self, formula: object) -> None:
        metadata = getattr(formula, "metadata", {})
        node_id = metadata.get("math_node_id") if isinstance(metadata, dict) else None
        if isinstance(node_id, str) and node_id:
            self.math_node_ids.append(node_id)

    def _convert_formula(
        self,
        formula: object,
        expression: str,
        *,
        display: bool = False,
    ) -> OMMLConversionResult:
        metadata = getattr(formula, "metadata", {})
        ast = metadata.get("ast") if isinstance(metadata, dict) else None
        if isinstance(ast, FormulaNode):
            return self.math_converter.convert_ast(
                ast,
                display=display,
                fallback_source=expression,
            )
        return self.math_converter.convert(expression, display=display)

    def _header_footer(self, doc: DocumentType) -> None:
        section = doc.sections[0]
        if self.template.header:
            run = section.header.paragraphs[0].add_run(self.template.header)
            _font(run, self.template.body_font, 9)
        if self.template.page_numbers:
            paragraph = section.footer.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            field = OxmlElement("w:fldSimple")
            field.set(qn("w:instr"), "PAGE")
            paragraph._p.append(field)


def _atomic_save(document: DocumentType, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(suffix=".docx", dir=path.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        document.save(str(temporary))
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def export_docx_blocks(
    blocks: list[TextBlock],
    path: Path,
    template: DocumentTemplate | None = None,
    math_export_mode: MathExportMode = MathExportMode.WORD_OMML,
) -> None:
    _atomic_save(DocxRenderer(template, math_export_mode).render(blocks), path)


def export_docx_tree(
    tree: DocumentTree,
    path: Path,
    template: DocumentTemplate | None = None,
    math_export_mode: MathExportMode = MathExportMode.WORD_OMML,
) -> None:
    _atomic_save(DocxRenderer(template, math_export_mode).render_tree(tree), path)


def export_docx(text: str, path: Path, template: DocumentTemplate | None = None) -> None:
    from cleantext_studio.cleaners import clean_text

    export_docx_blocks(clean_text(text).blocks, path, template)
