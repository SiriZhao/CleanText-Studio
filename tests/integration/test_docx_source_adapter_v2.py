from __future__ import annotations

from pathlib import Path

from docx import Document

from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.ast import NodeType


def test_docx_adapter_preserves_paragraph_table_order_and_native_table(tmp_path: Path) -> None:
    path = tmp_path / "source.docx"
    document = Document()
    document.add_heading("Chapter 1", level=1)
    document.add_paragraph("Before table")
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).text = "A"
    table.cell(0, 1).text = "B"
    table.cell(1, 0).text = "1"
    table.cell(1, 1).text = "$x^2$"
    document.add_paragraph("After table")
    document.add_paragraph("First item", style="List Number")
    document.save(path)

    tree = DocxSourceAdapter().read_tree(path)
    assert [node.node_type for node in tree.children] == [
        NodeType.HEADING,
        NodeType.PARAGRAPH,
        NodeType.TABLE,
        NodeType.PARAGRAPH,
        NodeType.LIST,
    ]
    table_node = tree.children[2]
    assert len(table_node.children) == 2
    assert all(len(row.children) == 2 for row in table_node.children)
    assert table_node.metadata["source_type"] == "docx_native"
