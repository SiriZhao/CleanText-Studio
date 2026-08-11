from __future__ import annotations

from pathlib import Path

from docx import Document

from cleantext_studio.cleaners import clean_text
from cleantext_studio.cleaners.tables import parse_table
from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.ast import NodeType
from cleantext_studio.exporters import export_docx_tree


def test_html_rowspan_and_colspan_build_a_logical_grid() -> None:
    table = parse_table(
        [
            "<table>",
            '<tr><th rowspan="2">A</th><th colspan="2">B</th></tr>',
            "<tr><td>C</td><td>D</td></tr>",
            "</table>",
        ],
        "html",
    )
    assert table is not None
    assert table.header_cells[0].row_span == 2
    assert table.header_cells[1].col_span == 2
    assert not table.cell_rows[0][0].is_merge_anchor
    assert table.cell_rows[0][0].merge_origin == (0, 0)


def test_merged_html_table_reaches_document_tree_and_docx_roundtrip(
    tmp_path: Path,
) -> None:
    source = (
        "<table><tr><th rowspan=\"2\">A</th>"
        '<th colspan="2">$E=mc^2$</th></tr>'
        "<tr><td>C</td><td>D</td></tr></table>"
    )
    result = clean_text(source)
    tree = result.document_tree
    assert tree is not None
    table = next(node for node in tree.children if node.node_type == NodeType.TABLE)
    header = table.children[0].children[1]
    assert header.row_span == 1
    assert header.col_span == 2
    assert any(
        child.node_type == NodeType.INLINE_MATH for child in _all_nodes(header)
    )

    path = tmp_path / "merged.docx"
    export_docx_tree(tree, path)
    reopened = DocxSourceAdapter().read_tree(path)
    reopened_table = next(
        node for node in reopened.children if node.node_type == NodeType.TABLE
    )
    reopened_header = reopened_table.children[0].children
    assert reopened_header[0].row_span == 2
    assert reopened_header[1].col_span == 2
    assert any(
        child.node_type == NodeType.INLINE_MATH for child in _all_nodes(reopened_header[1])
    )
    assert Document(path).tables[0].cell(0, 0).text == "A"


def _all_nodes(node: object) -> list[object]:
    output = [node]
    for child in getattr(node, "children", []):
        output.extend(_all_nodes(child))
    return output
