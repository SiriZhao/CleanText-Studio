from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

from docx import Document
from docx.enum.section import WD_ORIENT

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import (
    DocumentTree,
    LinkNode,
    NodeType,
    ParagraphNode,
    TableCellNode,
    TableNode,
    TableRowNode,
    TextRunNode,
)
from cleantext_studio.exporters import (
    DocumentExportQuality,
    DocxRenderer,
    evaluate_export_quality,
    export_docx,
    export_txt,
)
from cleantext_studio.models import DocumentTemplate, MathExportMode


def test_export_txt_normalizes_newlines(tmp_path: Path) -> None:
    path = tmp_path / "out.txt"
    export_txt("a\r\nb\rc", path, newline="\n")
    assert path.read_text(encoding="utf-8") == "a\nb\nc"


def test_docx_renderer_renders_ast_nodes_and_template(tmp_path: Path) -> None:
    result = clean_text(
        "# Title\n\nParagraph\n\n1. One\n2. Two\n\n"
        "| A | B |\n| - | - |\n| 1 | 2 |\n\n$$x^2$$"
    )
    renderer = DocxRenderer(
        DocumentTemplate(
            title_size=20,
            body_size=12,
            line_spacing=1.2,
            first_line_chars=1,
            margin_cm=2,
            page_numbers=True,
            header="CleanText",
        )
    )
    document = renderer.render_tree(result.document_tree)
    path = tmp_path / "styled.docx"
    document.save(path)
    reopened = Document(path)
    assert any(p.style.name.startswith("Heading") for p in reopened.paragraphs)
    assert reopened.tables
    assert reopened.sections[0].header.paragraphs[0].text == "CleanText"


def test_wide_table_uses_landscape_section(tmp_path: Path) -> None:
    rows = []
    for _ in range(2):
        rows.append(
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        children=[
                            ParagraphNode(
                                NodeType.PARAGRAPH,
                                children=[
                                    TextRunNode(NodeType.TEXT_RUN, normalized_text="x")
                                ],
                            )
                        ],
                        column=column,
                    )
                    for column in range(7)
                ],
            )
        )
    tree = DocumentTree([TableNode(NodeType.TABLE, children=rows)])
    renderer = DocxRenderer()
    document = renderer.render_tree(tree)
    assert document.sections[0].orientation == WD_ORIENT.LANDSCAPE


def test_hyperlink_and_export_quality_are_reported(tmp_path: Path) -> None:
    tree = DocumentTree(
        [
            ParagraphNode(
                NodeType.PARAGRAPH,
                children=[
                    LinkNode(
                        NodeType.LINK,
                        children=[
                            TextRunNode(
                                NodeType.TEXT_RUN, normalized_text="OpenAI"
                            )
                        ],
                        target="https://openai.com",
                    )
                ],
            )
        ]
    )
    renderer = DocxRenderer()
    document = renderer.render_tree(tree)
    quality = evaluate_export_quality([], renderer)
    assert quality.level
    assert quality.tables == 0
    path = tmp_path / "link.docx"
    document.save(path)
    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    assert b"w:hyperlink" in xml


def test_export_docx_compatibility_api(tmp_path: Path) -> None:
    path = tmp_path / "compat.docx"
    export_docx("paragraph", path)
    assert Document(path).paragraphs[0].text == "paragraph"


def test_document_export_quality_counts_fallbacks() -> None:
    renderer = DocxRenderer(math_export_mode=MathExportMode.LATEX_TEXT)
    renderer.formulas_as_text = 2
    quality = DocumentExportQuality("fallback", 0, 2, 1, 0, 0)
    assert quality.native_formulas == 0
    assert quality.fallback_formulas == 2
