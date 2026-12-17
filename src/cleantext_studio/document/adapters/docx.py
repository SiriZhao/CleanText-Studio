"""Native DOCX source adapter preserving body order and table structure."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.document import Document as DocumentObject
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from lxml import etree  # type: ignore[import-untyped]

from cleantext_studio.math import OMMLImporter, UnicodeFormulaRenderer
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
from ..links import safe_hyperlink
from ..projection import project_text
from .docx_package import UnsafeDocxError, check_grid, checked_package


class DocxSourceAdapter:
    source_format = "docx"

    def read(self, path: Path) -> str:
        """Compatibility text view generated from the native ordered AST."""
        return self._tree_text(self.read_tree(path))

    def read_tree(self, path: Path) -> DocumentTree:
        with checked_package(path) as package:
            document = Document(package)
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
                elif node.normalized_text or node.children or isinstance(node, CodeBlockNode):
                    pending_list = None
                    if (
                        isinstance(node, CodeBlockNode)
                        and node.metadata.get("web_code")
                        and children
                        and children[-1].metadata.get("web_code_language")
                        and children[-1].source_range[1] == position - 1
                        and re.fullmatch(r"[\w.+#-]{1,64}", children[-1].normalized_text)
                    ):
                        label = children.pop()
                        node.metadata["code_language"] = label.normalized_text
                        node.source_range = (position - 1, position)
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
        style_id = paragraph._p.style
        source_range = (position, position)
        web_code = style_id == "CleanTextCode" or style == "CleanText Code"
        if web_code or style.casefold() == "code" or style.casefold().startswith("code:"):
            # The Web exporter writes a single paragraph with w:br between lines.
            # Read literal text before math detection can consume dollar pairs.
            return CodeBlockNode(
                NodeType.CODE_BLOCK,
                source_range=source_range,
                source_format=self.source_format,
                metadata={"code_language": style.partition(":")[2].strip(), "web_code": web_code},
                original_text=paragraph.text,
                normalized_text=paragraph.text,
            )
        metadata: dict[str, object] = {
            "docx_style": style,
            "bidi": paragraph._p.pPr is not None and paragraph._p.pPr.find(qn("w:bidi")) is not None,
        }
        if style_id == "CleanTextCodeLanguage" or style == "CleanText Code Language":
            metadata["web_code_language"] = True
        heading_level = self._heading_level(style)
        children = self._paragraph_children(paragraph)
        # python-docx's Paragraph.text ignores both m:oMath and m:oMathPara.
        text = "".join(child.normalized_text for child in children)
        if heading_level is not None:
            return HeadingNode(
                NodeType.HEADING,
                children=children,
                source_range=source_range,
                source_format=self.source_format,
                metadata=metadata,
                original_text=text,
                normalized_text=text,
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
                original_text=text,
                normalized_text=text,
            )
        return ParagraphNode(
            NodeType.PARAGRAPH,
            children=children,
            source_range=source_range,
            source_format=self.source_format,
            metadata=metadata,
            original_text=text,
            normalized_text=text,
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
        style = run_properties.find(qn("w:rStyle")) if run_properties is not None else None
        if style is not None and style.get(qn("w:val"), "").casefold() in {
            "code", "codechar", "verbatimchar", "sourcecode", "inlinecode", "cleantextinlinecode",
        }:
            return [TextRunNode(
                NodeType.TEXT_RUN, original_text=text, normalized_text=text, metadata={"code": True}
            )]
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
            if relationship is not None and relationship.is_external:
                target = str(getattr(relationship, "target_ref", ""))
        if anchor := element.get(qn("w:anchor")):
            target += "#" + anchor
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
            warnings=[] if safe_hyperlink(target) else ["docx_inactive_hyperlink"],
            source_format=self.source_format,
            original_text=text,
            normalized_text=text,
        )

    def _omml_node(self, element: Any, *, display: bool) -> DocumentNode:
        result = OMMLImporter().import_element(element)
        raw = etree.tostring(element, encoding="unicode")
        fallback = (
            UnicodeFormulaRenderer().render(result.ast)
            if result.ast is not None
            else result.fallback_text or raw
        )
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
            warnings=list(result.warnings),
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

    def _table(self, table: Table, position: int, depth: int = 0) -> TableNode:
        """Track active anchors by grid column, without python-docx's cell replication."""
        if depth > 8:
            raise UnsafeDocxError("docx_table_depth_limit")
        rows: list[DocumentNode] = []
        active: dict[int, TableCellNode] = {}
        row_count = len(table.rows)
        for row_index, row in enumerate(table.rows):
            cells: list[DocumentNode] = []
            following: dict[int, TableCellNode] = {}
            props = row._tr.find(qn("w:trPr"))
            before = self._grid_value(props, "w:gridBefore", 0)
            after = self._grid_value(props, "w:gridAfter", 0)
            header_flag = props.find(qn("w:tblHeader")) if props is not None else None
            header = row_index == 0 if header_flag is None else (
                header_flag.get(qn("w:val"), "1").casefold() not in {"0", "off", "false"}
            )
            column = before
            for tc in row._tr.findall(qn("w:tc")):
                span = self._grid_value(tc.tcPr, "w:gridSpan", 1)
                check_grid(row_count, column + span)
                merge = tc.tcPr.find(qn("w:vMerge")) if tc.tcPr is not None else None
                cell = self._cell(_Cell(tc, table), column, header, depth)
                cell.row, cell.col_span = row_index, span
                if merge is not None:
                    value = merge.get(qn("w:val")) or "continue"
                    anchor = active.get(column)
                    if value == "restart":
                        following[column] = cell
                    elif value != "continue" or anchor is None:
                        cell.warnings.append("docx_orphan_vertical_merge")
                    elif cell.normalized_text.strip():
                        # Never hide substantive continuation text behind its anchor.
                        cell.warnings.append("docx_vertical_merge_contains_content")
                    else:
                        if anchor.col_span != span:
                            cell.warnings.append("docx_vertical_merge_width_mismatch")
                        cell.row_span = 0
                        cell.is_merge_anchor = False
                        cell.is_merge_continuation = True
                        cell.merge_origin = (anchor.row, anchor.column)
                        anchor.row_span += 1
                        following[column] = anchor
                cells.append(cell)
                column += span
            check_grid(row_count, column + after)
            active = following
            rows.append(
                TableRowNode(
                    NodeType.TABLE_ROW,
                    children=cells,
                    source_format=self.source_format,
                    metadata={
                        "row_index": row_index,
                        "grid_before": before,
                        "grid_after": after,
                        "explicit_header": header_flag is not None,
                    },
                    header=header,
                )
            )
        node = TableNode(
            NodeType.TABLE,
            children=rows,
            source_range=(position, position),
            source_format=self.source_format,
            metadata={"source_type": "docx_native", "confidence": 1.0},
        )
        node.normalized_text = node.original_text = project_text(node)
        return node

    @staticmethod
    def _grid_value(properties: Any, tag: str, default: int) -> int:
        element = properties.find(qn(tag)) if properties is not None else None
        if element is None:
            return default
        try:
            value = int(element.get(qn("w:val"), ""))
        except ValueError as exc:
            raise UnsafeDocxError("docx_invalid_grid_value") from exc
        if value < default:
            raise UnsafeDocxError("docx_invalid_grid_value")
        return value

    def _cell(self, cell: _Cell, column: int, header: bool, depth: int) -> TableCellNode:
        blocks = [
            self._paragraph(block, index)
            if isinstance(block, Paragraph)
            else self._table(block, index, depth + 1)
            for index, block in enumerate(cell.iter_inner_content())
        ]
        text = "\n".join(block.normalized_text for block in blocks)
        return TableCellNode(
            NodeType.TABLE_CELL,
            children=blocks,
            column=column,
            source_format=self.source_format,
            metadata={"header": header, "header_role": "header" if header else "data"},
            header_role="header" if header else "data",
            original_text=text,
            normalized_text=text,
        )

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

    _tree_text = staticmethod(project_text)
