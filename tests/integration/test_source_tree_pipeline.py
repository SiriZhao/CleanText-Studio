from __future__ import annotations

from pathlib import Path

from docx import Document

from cleantext_studio.document.ast import NodeType
from cleantext_studio.document.engine import SmartDocumentEngine
from cleantext_studio.document.source import SourceDocument
from cleantext_studio.importers import import_source
from cleantext_studio.math import OMMLConverter
from cleantext_studio.models import CleanOptions


def test_import_source_keeps_native_docx_tree_and_projection(tmp_path: Path) -> None:
    path = tmp_path / "source.docx"
    document = Document()
    document.add_heading("Chapter", level=1)
    paragraph = document.add_paragraph("Text ")
    converted = OMMLConverter().convert(r"\frac{a}{b}")
    assert converted.element is not None
    paragraph._p.append(converted.element)
    paragraph.add_run(" after")
    document.add_table(rows=1, cols=2)
    document.tables[0].cell(0, 0).text = "A"
    document.tables[0].cell(0, 1).text = "B"
    document.save(path)

    source = import_source(path)
    assert source.tree is not None
    assert source.source_format == "docx"
    assert "Text " in source.text_projection
    result = SmartDocumentEngine().process(source)
    assert result.document_tree is not None
    assert result.structure_report["table"] == 1
    assert result.structure_report["heading"] == 1
    assert result.structure_report["inline_math"] == 1
    assert "\\frac" not in result.text


def test_document_session_invalidates_source_tree_after_projection_edit() -> None:
    source = SourceDocument(
        text="Heading\nBody",
        source_format="docx",
        name="source.docx",
        tree=SmartDocumentEngine().process_tree(
            _tree_with_heading_and_body()
        ).document_tree,
    )
    assert source.tree is not None
    unchanged = SmartDocumentEngine().process(source)
    assert unchanged.structure_report["heading"] == 1
    edited = SourceDocument(
        text="Heading\nBody edited",
        source_format="docx",
        name="source.docx",
        tree=source.tree,
    )
    result = SmartDocumentEngine().process(edited.text, CleanOptions())
    assert "Body edited" in result.text


def _tree_with_heading_and_body():
    from cleantext_studio.document.ast import DocumentTree, HeadingNode, ParagraphNode, TextRunNode

    return DocumentTree(
        [
            HeadingNode(
                NodeType.HEADING,
                children=[TextRunNode(NodeType.TEXT_RUN, normalized_text="Heading")],
                level=1,
            ),
            ParagraphNode(
                NodeType.PARAGRAPH,
                children=[TextRunNode(NodeType.TEXT_RUN, normalized_text="Body")],
            ),
        ]
    )
