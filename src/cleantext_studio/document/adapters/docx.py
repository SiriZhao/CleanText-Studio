"""Native DOCX source adapter preserving body order and table structure."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.document import Document as DocumentObject
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph

from cleantext_studio.math.protector import MathProtector

from ..ast import (
    DocumentNode,
    DocumentTree,
    HeadingNode,
    InlineMathNode,
    LinkNode,
    ListItemNode,
    ListNode,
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
        children: list[DocumentNode] = []
        iterator = getattr(paragraph, "iter_inner_content", None)
        contents: list[Any] = list(iterator()) if callable(iterator) else list(paragraph.runs)
        for item in contents:
            if hasattr(item, "url"):
                text = str(getattr(item, "text", ""))
                target = str(getattr(item, "url", ""))
                children.append(
                    LinkNode(
                        NodeType.LINK,
                        children=self._inline_nodes(text),
                        target=target,
                        source_format=self.source_format,
                        original_text=text,
                        normalized_text=text,
                    )
                )
                continue
            text = str(getattr(item, "text", ""))
            if not text:
                continue
            formatting = {
                "bold": bool(getattr(item, "bold", False)),
                "italic": bool(getattr(item, "italic", False)),
            }
            inline = self._inline_nodes(text)
            for node in inline:
                if node.node_type == NodeType.TEXT_RUN:
                    node.metadata.update(formatting)
            children.extend(inline)
        return children or self._inline_nodes(paragraph.text)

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
        for row_index, row in enumerate(table.rows):
            cells: list[DocumentNode] = []
            for column, cell in enumerate(row.cells):
                cells.append(self._cell(cell, column, row_index == 0))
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
        return TableCellNode(
            NodeType.TABLE_CELL,
            children=paragraphs,
            column=column,
            source_format=self.source_format,
            metadata={"header": header},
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

    @staticmethod
    def _tree_text(tree: DocumentTree) -> str:
        lines: list[str] = []
        for node in tree.children:
            if node.node_type == NodeType.TABLE:
                for row in node.children:
                    lines.append("\t".join(cell.normalized_text for cell in row.children))
            elif node.node_type == NodeType.LIST:
                lines.extend(item.normalized_text for item in node.children)
            else:
                lines.append(node.normalized_text)
        return "\n".join(lines)
