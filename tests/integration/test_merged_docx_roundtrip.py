from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml import parse_xml

from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.ast import NodeType
from cleantext_studio.document.engine import SmartDocumentEngine
from cleantext_studio.exporters import export_docx_tree

TABLES_XML = """
<w:tbl xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:tr>
    <w:tc>
      <w:tcPr>
        <w:gridSpan w:val="2"/>
        <w:vMerge w:val="restart"/>
      </w:tcPr>
      <w:p><w:r><w:t>A</w:t></w:r></w:p>
    </w:tc>
    <w:tc>
      <w:tcPr/>
      <w:p><w:r><w:t>C</w:t></w:r></w:p>
    </w:tc>
  </w:tr>
  <w:tr>
    <w:tc>
      <w:tcPr><w:vMerge/></w:tcPr>
      <w:p/>
    </w:tc>
    <w:tc>
      <w:tcPr/>
      <w:p><w:r><w:t>D</w:t></w:r></w:p>
    </w:tc>
    <w:tc>
      <w:tcPr/>
      <w:p><w:r><w:t>E</w:t></w:r></w:p>
    </w:tc>
  </w:tr>
</w:tbl>
"""


def _write_merged_docx(path: Path) -> None:
    document = Document()
    document.element.body.append(parse_xml(TABLES_XML))
    document.save(path)


def test_docx_gridspan_and_vmerge_are_read_into_the_canonical_tree(
    tmp_path: Path,
) -> None:
    path = tmp_path / "merged.docx"
    _write_merged_docx(path)
    tree = DocxSourceAdapter().read_tree(path)
    table = next(node for node in tree.children if node.node_type == NodeType.TABLE)
    first = table.children[0].children[0]
    continuation = table.children[1].children[0]
    assert first.row_span == 2
    assert first.col_span == 2
    assert first.is_merge_anchor
    assert not continuation.is_merge_anchor
    assert continuation.merge_origin == (0, 0)


def test_merged_docx_roundtrip_preserves_gridspan_and_vmerge(
    tmp_path: Path,
) -> None:
    path = tmp_path / "merged.docx"
    _write_merged_docx(path)
    source_tree = DocxSourceAdapter().read_tree(path)
    result = SmartDocumentEngine().process_tree(source_tree)
    assert result.document_tree is not None
    output = tmp_path / "merged-output.docx"
    export_docx_tree(result.document_tree, output)
    reopened_tree = DocxSourceAdapter().read_tree(output)
    table = next(node for node in reopened_tree.children if node.node_type == NodeType.TABLE)
    assert table.children[0].children[0].row_span == 2
    assert table.children[0].children[0].col_span == 2
    assert not table.children[1].children[0].is_merge_anchor
    assert table.children[1].children[1].normalized_text == "D"
