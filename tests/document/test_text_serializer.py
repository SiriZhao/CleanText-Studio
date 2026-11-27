from __future__ import annotations

from cleantext_studio.document.ast import (
    DocumentTree,
    HeadingNode,
    InlineMathNode,
    ListItemNode,
    ListNode,
    NodeType,
    ParagraphNode,
    TableCellNode,
    TableNode,
    TableRowNode,
    TextRunNode,
)
from cleantext_studio.document.serializer import TextSerializer


def test_text_serializer_keeps_flat_mode_and_skips_merge_continuations() -> None:
    table = TableNode(
        NodeType.TABLE,
        children=[
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        children=[
                            ParagraphNode(
                                NodeType.PARAGRAPH,
                                children=[
                                    TextRunNode(
                                        NodeType.TEXT_RUN, normalized_text="A"
                                    )
                                ],
                            )
                        ],
                        row_span=2,
                    ),
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        children=[
                            ParagraphNode(
                                NodeType.PARAGRAPH,
                                children=[
                                    TextRunNode(
                                        NodeType.TEXT_RUN, normalized_text="B"
                                    )
                                ],
                            )
                        ],
                        col_span=2,
                    ),
                ],
            ),
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        is_merge_anchor=False,
                        is_merge_continuation=True,
                    ),
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        children=[
                            ParagraphNode(
                                NodeType.PARAGRAPH,
                                children=[
                                    TextRunNode(
                                        NodeType.TEXT_RUN, normalized_text="C"
                                    )
                                ],
                            )
                        ],
                    ),
                ],
            ),
        ],
    )
    tree = DocumentTree(
        [
            HeadingNode(
                NodeType.HEADING,
                children=[
                    TextRunNode(NodeType.TEXT_RUN, normalized_text="Title")
                ],
                level=1,
            ),
            ParagraphNode(
                NodeType.PARAGRAPH,
                children=[
                    TextRunNode(NodeType.TEXT_RUN, normalized_text="Body "),
                    InlineMathNode(
                        NodeType.INLINE_MATH, normalized_text="x"
                    ),
                ],
            ),
            ListNode(
                NodeType.LIST,
                children=[
                    ListItemNode(
                        NodeType.LIST_ITEM,
                        children=[
                            TextRunNode(NodeType.TEXT_RUN, normalized_text="item")
                        ],
                    )
                ],
            ),
            table,
        ]
    )
    text = TextSerializer().render(tree)
    assert text == "Title\nBody x\nitem\nA\nB\nC"
    assert "x" in text
