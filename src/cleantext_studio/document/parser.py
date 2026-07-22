"""Adapter from stable cleaner blocks to the unified document AST."""

from __future__ import annotations

from cleantext_studio.models import (
    CleanResult,
    InlineRunType,
    MathDisplayMode,
    TextBlock,
    TextBlockType,
)

from .ast import (
    CodeBlockNode,
    DocumentNode,
    DocumentTree,
    HeadingNode,
    InlineMathNode,
    ListItemNode,
    ListNode,
    MathBlockNode,
    NodeType,
    ParagraphNode,
    QuoteNode,
    RawFallbackNode,
    TableCellNode,
    TableNode,
    TableRowNode,
    TextRunNode,
)


class DocumentParser:
    """Create a structural tree from the lossless cleaning result.

    This parser deliberately consumes the established protected math/table
    blocks instead of trying to parse a second, incompatible document model.
    """

    def parse_result(self, result: CleanResult) -> DocumentTree:
        return self.parse_blocks(result.blocks)

    def parse_blocks(self, blocks: list[TextBlock]) -> DocumentTree:
        """Parse stable blocks and coalesce adjacent list items.

        The cleaner emits one protected block per list item.  The structure
        model deliberately groups them so preview and DOCX share one numbering
        decision rather than duplicating source markers.
        """
        children: list[DocumentNode] = []
        pending: ListNode | None = None
        for block in blocks:
            if not block.text:
                continue
            is_list = block.type in {TextBlockType.LIST_ITEM, TextBlockType.ORDERED_LIST_ITEM}
            ordered = block.type == TextBlockType.ORDERED_LIST_ITEM
            if is_list:
                item = self._base(block, ListItemNode(NodeType.LIST_ITEM, children=self._runs(block)))
                if pending is None or pending.ordered != ordered:
                    pending = ListNode(NodeType.LIST, ordered=ordered)
                    children.append(pending)
                pending.children.append(item)
                continue
            pending = None
            children.append(self._block(block))
        tree = DocumentTree(children=children)
        self._assign_node_ids(tree)
        return tree

    @staticmethod
    def _assign_node_ids(tree: DocumentTree) -> None:
        index = 0

        def visit(node: DocumentNode) -> None:
            nonlocal index
            node.node_id = f"node-{index:05d}"
            index += 1
            for child in node.children:
                visit(child)

        visit(tree)

    def _base(self, block: TextBlock, node: DocumentNode) -> DocumentNode:
        node.source_range = (block.source_start, block.source_end)
        node.source_format = "markdown" if block.original_text != block.text else "plain_text"
        node.metadata["legacy_block"] = block
        node.original_text = block.original_text
        node.normalized_text = block.text
        node.warnings.extend(block.warnings)
        return node

    def _block(self, block: TextBlock) -> DocumentNode:
        if block.table is not None:
            return self._table(block)
        if block.math is not None:
            return self._base(
                block,
                MathBlockNode(NodeType.MATH_BLOCK, metadata={"math": block.math}),
            )
        if block.type == TextBlockType.CODE:
            return self._base(block, CodeBlockNode(NodeType.CODE_BLOCK))
        if block.type == TextBlockType.QUOTE:
            return self._base(block, QuoteNode(NodeType.QUOTE, children=self._runs(block)))
        if block.type.value.startswith("heading") or block.type == TextBlockType.TITLE:
            level = block.heading_level or self._heading_level(block.type)
            return self._base(block, HeadingNode(NodeType.HEADING, children=self._runs(block), level=level))
        if block.type == TextBlockType.HORIZONTAL_RULE:
            return self._base(block, RawFallbackNode(NodeType.HORIZONTAL_RULE))
        return self._base(block, ParagraphNode(NodeType.PARAGRAPH, children=self._runs(block)))

    @staticmethod
    def _heading_level(kind: TextBlockType) -> int:
        return {TextBlockType.TITLE: 1, TextBlockType.HEADING_1: 1, TextBlockType.HEADING_2: 2, TextBlockType.HEADING_3: 3}.get(kind, 1)

    @staticmethod
    def _runs(block: TextBlock) -> list[DocumentNode]:
        runs: list[DocumentNode] = []
        for run in block.runs:
            if run.type == InlineRunType.INLINE_MATH and run.math is not None:
                node_class = (
                    MathBlockNode
                    if run.math.display_mode == MathDisplayMode.BLOCK
                    else InlineMathNode
                )
                runs.append(
                    node_class(
                        NodeType.MATH_BLOCK
                        if node_class is MathBlockNode
                        else NodeType.INLINE_MATH,
                        metadata={"math": run.math},
                        original_text=run.text,
                        normalized_text=run.math.normalized_text,
                    )
                )
            else:
                runs.append(TextRunNode(NodeType.TEXT_RUN, original_text=run.text, normalized_text=run.text))
        return runs or [TextRunNode(NodeType.TEXT_RUN, original_text=block.text, normalized_text=block.text)]

    def _table(self, block: TextBlock) -> TableNode:
        assert block.table is not None
        data = block.table
        rows: list[DocumentNode] = []
        header_cells: list[DocumentNode] = [
            self._cell(cell, index, data.alignments[index] if index < len(data.alignments) else "left")
            for index, cell in enumerate(data.header_cells)
        ]
        for cell in header_cells:
            cell.metadata["header"] = True
        rows.append(TableRowNode(NodeType.TABLE_ROW, header_cells, header=True))
        for _row_index, row in enumerate(data.cell_rows):
            cells: list[DocumentNode] = [
                self._cell(cell, column, data.alignments[column] if column < len(data.alignments) else "left")
                for column, cell in enumerate(row)
            ]
            rows.append(TableRowNode(NodeType.TABLE_ROW, cells, header=False))
        node = TableNode(NodeType.TABLE, rows, metadata={"table": data})
        return self._base(block, node)  # type: ignore[return-value]

    def _cell(self, cell: object, column: int, alignment: str) -> TableCellNode:
        from cleantext_studio.models import TableCellData

        assert isinstance(cell, TableCellData)
        synthetic = TextBlock(TextBlockType.PARAGRAPH, cell.raw_source, cell.text, 0, runs=cell.runs)
        return TableCellNode(
            NodeType.TABLE_CELL,
            children=[ParagraphNode(NodeType.PARAGRAPH, children=self._runs(synthetic))],
            column=column,
            alignment=alignment,
            original_text=cell.raw_source,
            normalized_text=cell.text,
        )
