"""Native DOCX source adapter preserving body order and table structure."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.document import Document as DocumentObject
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from lxml import etree  # type: ignore[import-untyped]

from cleantext_studio.math import OMMLImporter
from cleantext_studio.math.protector import MathProtector
from cleantext_studio.models import MathBlockData, MathDisplayMode, MathFormat

from ..ast import (
    CodeBlockNode,
    DocumentNode,
    DocumentTree,
    HeadingNode,
    InlineMathNode,
    LinkNode,
    ListItemNode,
    ListNode,
    MathBlockNode,
    NodeType,
    ParagraphNode,
    TableCellNode,
    TableNode,
    TableRowNode,
    TextRunNode,
)


class DocxSourceAdapter:
    source_format = "docx"

    def read(self, path: Path) -> str:
        """Compatibility text view generated from the native ordered AST."""
        return self._tree_text(self.read_tree(path))

    def read_tree(self, path: Path) -> DocumentTree:
        document = Document(str(path))
        children: list[DocumentNode] = []
        pending_list: ListNode | None = None
        for position, block in enumerate(self._iter_body(document)):
            if isinstance(block, Paragraph):
                node = self._paragraph(block, position)
                if isinstance(node, ListItemNode):
                    ordered = bool(node.metadata.get("ordered"))
                    if pending_list is None or pending_list.ordered != ordered:
                        pending_list = ListNode(
                            NodeType.LIST,
                            ordered=ordered,
                            source_format=self.source_format,
                            metadata={"native_numbering": True},
                        )
                        children.append(pending_list)
                    pending_list.children.append(node)
                elif node.normalized_text or node.children:
                    pending_list = None
                    children.append(node)
            else:
                pending_list = None
                children.append(self._table(block, position))
        tree = DocumentTree(children)
        tree.source_format = self.source_format
        self._assign_ids(tree)
        return tree

    @staticmethod
    def _iter_body(document: DocumentObject) -> list[Paragraph | Table]:
        blocks: list[Paragraph | Table] = []
        for child in document.element.body.iterchildren():
            if child.tag == qn("w:p"):
                blocks.append(Paragraph(child, document))
            elif child.tag == qn("w:tbl"):
                blocks.append(Table(child, document))
        return blocks

    def _paragraph(self, paragraph: Paragraph, position: int) -> DocumentNode:
        style = paragraph.style.name if paragraph.style is not None else ""
        metadata: dict[str, object] = {
            "docx_style": style,
            "bidi": paragraph._p.pPr is not None and paragraph._p.pPr.find(qn("w:bidi")) is not None,
        }
        source_range = (position, position)
        heading_level = self._heading_level(style)
        children = self._paragraph_children(paragraph)
        if heading_level is not None:
            return HeadingNode(
                NodeType.HEADING,
                children=children,
                source_range=source_range,
                source_format=self.source_format,
                metadata=metadata,
                original_text=paragraph.text,
                normalized_text=paragraph.text,
                level=heading_level,
            )
        ordered = self._ordered_list(paragraph, style)
        if ordered is not None:
            metadata["ordered"] = ordered
            metadata["list_level"] = self._list_level(paragraph)
            return ListItemNode(
                NodeType.LIST_ITEM,
                children=children,
                source_range=source_range,
                source_format=self.source_format,
                metadata=metadata,
                original_text=paragraph.text,
                normalized_text=paragraph.text,
            )
        if style.casefold() == "code" or style.casefold().startswith("code:"):
            language = style.partition(":")[2].strip()
            return CodeBlockNode(
                NodeType.CODE_BLOCK,
                children=children,
                source_range=source_range,
                source_format=self.source_format,
                metadata={"code_language": language},
                original_text=paragraph.text,
                normalized_text=paragraph.text,
            )
        return ParagraphNode(
            NodeType.PARAGRAPH,
            children=children,
            source_range=source_range,
            source_format=self.source_format,
            metadata=metadata,
            original_text=paragraph.text,
            normalized_text=paragraph.text,
        )

    def _paragraph_children(self, paragraph: Paragraph) -> list[DocumentNode]:
        """Read paragraph XML in document order, including native Office Math."""

        children: list[DocumentNode] = []
        for child in paragraph._p.iterchildren():
            if child.tag in {
                qn("w:pPr"),
                qn("w:bookmarkStart"),
                qn("w:bookmarkEnd"),
                qn("w:proofErr"),
                qn("w:commentRangeStart"),
                qn("w:commentRangeEnd"),
                qn("w:commentReference"),
            }:
                continue
            if child.tag == qn("w:r"):
                children.extend(self._xml_run(child))
            elif child.tag == qn("w:hyperlink"):
                children.append(self._xml_hyperlink(paragraph, child))
            elif child.tag == qn("m:oMath"):
                children.append(self._omml_node(child, display=False))
            elif child.tag == qn("m:oMathPara"):
                children.append(self._omml_node(child, display=True))
        return children or self._inline_nodes(paragraph.text)

    @staticmethod
    def _xml_run(run: Any) -> list[DocumentNode]:
        text_parts: list[str] = []
        for item in run:
            if item.tag == qn("w:t"):
                text_parts.append(item.text or "")
            elif item.tag in {qn("w:br"), qn("w:cr")}:
                text_parts.append("\n")
            elif item.tag == qn("w:tab"):
                text_parts.append("\t")
        text = "".join(text_parts)
        if not text:
            return []
        run_properties = run.find(qn("w:rPr"))
        bold = run_properties.find(qn("w:b")) if run_properties is not None else None
        italic = run_properties.find(qn("w:i")) if run_properties is not None else None
        formatting = {
            "bold": bold is not None and bold.get(qn("w:val"), "1").casefold() not in {"0", "false", "off"},
            "italic": italic is not None and italic.get(qn("w:val"), "1").casefold() not in {"0", "false", "off"},
        }
        inline = DocxSourceAdapter._inline_nodes(text)
        for node in inline:
            if node.node_type == NodeType.TEXT_RUN:
                node.metadata.update(formatting)
        return inline

    def _xml_hyperlink(self, paragraph: Paragraph, element: Any) -> LinkNode:
        target = ""
        relationship_id = element.get(qn("r:id"))
        if relationship_id:
            relationship = paragraph.part.rels.get(relationship_id)
            if relationship is not None:
                target = str(getattr(relationship, "target_ref", ""))
        children: list[DocumentNode] = []
        for child in element:
            if child.tag == qn("w:r"):
                children.extend(self._xml_run(child))
            elif child.tag == qn("m:oMath"):
                children.append(self._omml_node(child, display=False))
        if not children:
            children = [TextRunNode(NodeType.TEXT_RUN, original_text="", normalized_text="")]
        text = "".join(node.normalized_text for node in children)
        return LinkNode(
            NodeType.LINK,
            children=children,
            target=target,
            source_format=self.source_format,
            original_text=text,
            normalized_text=text,
        )

    def _omml_node(self, element: Any, *, display: bool) -> DocumentNode:
        result = OMMLImporter().import_element(element)
        raw = etree.tostring(element, encoding="unicode")
        fallback = result.fallback_text or raw
        data = MathBlockData(
            source_text=fallback,
            normalized_text=fallback,
            math_format=MathFormat.UNKNOWN,
            display_mode=MathDisplayMode.BLOCK if display else MathDisplayMode.INLINE,
            warnings=list(result.warnings),
            metadata={
                "ast": result.ast,
                "source_format": "omml",
                "parse_status": "native_ast" if result.ast is not None else "unsupported_omml",
                "omml_raw": raw,
            },
            raw_source=raw,
            expression_source=raw,
            conversion_status="imported",
        )
        node_type = NodeType.MATH_BLOCK if display else NodeType.INLINE_MATH
        node_class = MathBlockNode if display else InlineMathNode
        return node_class(
            node_type,
            metadata={"math": data},
            original_text=fallback,
            normalized_text=fallback,
            source_format=self.source_format,
        )

    @staticmethod
    def _inline_nodes(text: str) -> list[DocumentNode]:
        _protected_text, formulas = MathProtector().protect_inline(text)
        nodes: list[DocumentNode] = []
        cursor = 0
        for formula in formulas:
            start = text.find(formula.data.source_text, cursor)
            if start < 0:
                continue
            if start > cursor:
                value = text[cursor:start]
                nodes.append(TextRunNode(NodeType.TEXT_RUN, original_text=value, normalized_text=value))
            nodes.append(
                InlineMathNode(
                    NodeType.INLINE_MATH,
                    metadata={"math": formula.data},
                    original_text=formula.data.source_text,
                    normalized_text=formula.data.normalized_text,
                )
            )
            cursor = start + len(formula.data.source_text)
        if cursor < len(text):
            value = text[cursor:]
            nodes.append(TextRunNode(NodeType.TEXT_RUN, original_text=value, normalized_text=value))
        return nodes or [TextRunNode(NodeType.TEXT_RUN, original_text=text, normalized_text=text)]

    def _table(self, table: Table, position: int) -> TableNode:
        rows: list[DocumentNode] = []
        for row_index, cells in enumerate(self._logical_table_nodes(table)):
            rows.append(
                TableRowNode(
                    NodeType.TABLE_ROW,
                    children=cells,
                    source_format=self.source_format,
                    metadata={"row_index": row_index},
                    header=row_index == 0,
                )
            )
        return TableNode(
            NodeType.TABLE,
            children=rows,
            source_range=(position, position),
            source_format=self.source_format,
            metadata={"source_type": "docx_native", "confidence": 1.0},
        )

    def _cell(self, cell: _Cell, column: int, header: bool) -> TableCellNode:
        paragraphs = [self._paragraph(paragraph, 0) for paragraph in cell.paragraphs]
        for paragraph in paragraphs:
            paragraph.source_format = self.source_format
        text = "\n".join(paragraph.text for paragraph in cell.paragraphs)
        node = TableCellNode(
            NodeType.TABLE_CELL,
            children=paragraphs,
            row=0,
            column=column,
            source_format=self.source_format,
            metadata={"header": header},
            original_text=text,
            normalized_text=text,
        )
        node.metadata["header_role"] = "header" if header else "data"
        return node

    @staticmethod
    def _logical_table_nodes(table: Table) -> list[list[DocumentNode]]:
        """Read OOXML directly so gridSpan/vMerge are not flattened by row.cells."""

        physical_rows: list[list[tuple[_Cell, int, str | None]]] = []
        for row in table.rows:
            cells: list[tuple[_Cell, int, str | None]] = []
            for tc in row._tr.findall(qn("w:tc")):
                tc_pr = tc.tcPr
                grid_span = 1
                v_merge: str | None = None
                if tc_pr is not None:
                    grid = tc_pr.find(qn("w:gridSpan"))
                    if grid is not None:
                        try:
                            grid_span = max(1, int(grid.get(qn("w:val"), "1")))
                        except ValueError:
                            grid_span = 1
                    merge = tc_pr.find(qn("w:vMerge"))
                    if merge is not None:
                        v_merge = str(merge.get(qn("w:val")) or "continue")
                cells.append((_Cell(tc, table), grid_span, v_merge))
            physical_rows.append(cells)

        node_rows: list[list[DocumentNode]] = []
        for row_index, row in enumerate(physical_rows):
            nodes: list[TableCellNode] = []
            column = 0
            for cell, grid_span, v_merge in row:
                node = DocxSourceAdapter()._cell(cell, column, row_index == 0)
                node.row = row_index
                node.column = column
                node.col_span = grid_span
                if v_merge is None or v_merge == "restart":
                    node.is_merge_anchor = True
                    node.is_merge_continuation = False
                    node.row_span = 1
                else:
                    node.is_merge_anchor = False
                    node.is_merge_continuation = True
                    node.row_span = 0
                nodes.append(node)
                column += grid_span
            node_rows.append(list[DocumentNode](nodes))

        for row_index, row in enumerate(node_rows):
            for table_cell in row:
                if not bool(getattr(table_cell, "is_merge_anchor", True)):
                    continue
                row_span = 1
                for next_row_index in range(row_index + 1, len(node_rows)):
                    continuation = next(
                        (
                            item
                            for item in node_rows[next_row_index]
                            if int(getattr(item, "column", 0))
                            == int(getattr(table_cell, "column", 0))
                            and bool(getattr(item, "is_merge_continuation", False))
                        ),
                        None,
                    )
                    if continuation is None:
                        break
                    continuation.merge_origin = (  # type: ignore[attr-defined]
                        row_index,
                        int(getattr(table_cell, "column", 0)),
                    )
                    row_span += 1
                table_cell.row_span = row_span  # type: ignore[attr-defined]
        return node_rows

    @staticmethod
    def _heading_level(style: str) -> int | None:
        lowered = style.casefold()
        if lowered.startswith("heading"):
            suffix = lowered.removeprefix("heading").strip()
            return int(suffix) if suffix.isdigit() else 1
        return 1 if style in {"标题", "標題"} else None

    @staticmethod
    def _ordered_list(paragraph: Paragraph, style: str) -> bool | None:
        if style.casefold().startswith("list number"):
            return True
        if style.casefold().startswith("list bullet"):
            return False
        ppr = paragraph._p.pPr
        if ppr is not None and ppr.numPr is not None:
            return "bullet" not in style.casefold()
        return None

    @staticmethod
    def _list_level(paragraph: Paragraph) -> int:
        ppr = paragraph._p.pPr
        if ppr is not None and ppr.numPr is not None:
            num_pr: Any = ppr.numPr
            level = num_pr.find(qn("w:ilvl"))
            if level is not None:
                return int(level.get(qn("w:val"), "0"))
        return 0

    @staticmethod
    def _assign_ids(tree: DocumentTree) -> None:
        index = 0

        def visit(node: DocumentNode) -> None:
            nonlocal index
            node.node_id = f"node-{index:05d}"
            index += 1
            for child in node.children:
                visit(child)

        visit(tree)

    @staticmethod
    def _tree_text(tree: DocumentTree) -> str:
        lines: list[str] = []
        for node in tree.children:
            if node.node_type == NodeType.TABLE:
                for row in node.children:
                    lines.append(
                        "\t".join(
                            cell.normalized_text
                            for cell in row.children
                            if bool(getattr(cell, "is_merge_anchor", True))
                        )
                    )
            elif node.node_type == NodeType.LIST:
                lines.extend(item.normalized_text for item in node.children)
            else:
                lines.append(node.normalized_text)
        return "\n".join(lines)
