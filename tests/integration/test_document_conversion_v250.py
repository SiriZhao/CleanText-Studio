from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from cleantext_studio.converters import (
    ConversionError,
    ConversionFormat,
    ConversionMode,
    ConversionResult,
    DocumentConverter,
    LegacyDocUnavailableError,
    detect_format,
)
from cleantext_studio.converters.engine import tree_to_markdown, txt_to_markdown
from cleantext_studio.document.ast import (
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
    QuoteNode,
    TableCellNode,
    TableNode,
    TableRowNode,
    TextRunNode,
)
from cleantext_studio.math import OMMLConverter


def test_showcase_semantic_roundtrip_keeps_pipe_code_links_and_math(tmp_path: Path) -> None:
    converter = DocumentConverter()
    source = Path("evaluation/showcase/field-notes.md")
    first = tmp_path / "first.docx"
    middle = tmp_path / "roundtrip.md"
    final = tmp_path / "final.docx"
    result = converter.convert_file(source, first)
    assert result.stats == {"tables": 1, "formulas": 3}
    assert all("Run 07" not in message and "A-01" not in message for message in result.warnings)
    assert any(item.kind == "table:inferred_divider" for item in result.residuals)
    converter.convert_file(first, middle)
    markdown = middle.read_text(encoding="utf-8")
    assert "`a|b`" in markdown
    assert r"$\frac{1}{\sqrt{x_{i}}}$" in markdown
    assert r"$$" + "\n" + r"\sum_{i=1}^{n}{x_{i}}" + "\n$$" in markdown
    converter.convert_file(middle, final)
    for path in (first, final):
        doc = Document(path)
        assert len(doc.tables) == 1
        cell = doc.tables[0].cell(1, 2)
        assert cell.text == "a|b"
        assert cell.paragraphs[0].runs[0].style.name == "InlineCode"
        assert len(list(doc.element.iter(qn("m:oMath")))) == 3
        assert len(list(doc.element.iter(qn("m:nary")))) == 1
        assert len(list(doc.element.iter(qn("m:sSubSup")))) == 1
        assert [link.address for p in doc.paragraphs for link in p.hyperlinks] == [
            "https://example.org/run?trial=7"
        ]


def test_native_markdown_diagnostics_cover_nested_merged_and_unsupported_content(
    tmp_path: Path,
) -> None:
    source = tmp_path / "mixed.docx"
    doc = Document()
    cell = doc.add_table(rows=2, cols=2).cell(0, 0)
    cell = cell.merge(doc.tables[0].cell(1, 0))
    cell.text = "x"
    cell.add_table(rows=1, cols=1).cell(0, 0).text = "nested"
    cell.paragraphs[-1]._p.append(OMMLConverter().convert(r"\frac{1}{2}").element)
    unsupported = OxmlElement("m:oMath")
    unsupported.append(OxmlElement("m:phant"))
    doc.add_paragraph()._p.append(unsupported)
    doc.save(source)
    result = DocumentConverter().convert_file(source, tmp_path / "out.md")
    assert result.lossy
    assert result.residuals[0].kind == "unsupported_omml"
    assert result.residuals[0].block_id
    assert result.content and result.content.count("<table>") == 2
    assert r"$\frac{1}{2}$" in result.content
    assert "<m:phant" in result.content


def test_merged_word_html_contains_formatted_code_and_only_safe_link_targets() -> None:
    def span(value: str, **metadata: object) -> TextRunNode:
        return TextRunNode(NodeType.TEXT_RUN, normalized_text=value, metadata=metadata)

    cell = TableCellNode(
        NodeType.TABLE_CELL,
        col_span=2,
        children=[
            ParagraphNode(NodeType.PARAGRAPH, children=[
                LinkNode(
                    NodeType.LINK, target="https://example.org/?a=1&b=2",
                    children=[span("open", bold=True, italic=True)],
                ),
                LinkNode(NodeType.LINK, target="file:///private", children=[span("label")]),
            ]),
            CodeBlockNode(NodeType.CODE_BLOCK, normalized_text="<literal>"),
        ],
    )
    row = TableRowNode(NodeType.TABLE_ROW, children=[cell])
    tree = DocumentTree([TableNode(NodeType.TABLE, children=[row])])
    value = tree_to_markdown(tree)
    assert 'href="https://example.org/?a=1&amp;b=2"' in value
    assert "<em><strong>open</strong></em>" in value
    assert "label<br><code>&lt;literal&gt;</code>" in value
    assert "file:///" not in value


def test_word_import_rejects_text_sources_and_unsupported_doc_outputs(tmp_path: Path) -> None:
    converter = DocumentConverter()
    with pytest.raises(ConversionError, match="requires DOCX or DOC"):
        converter.read_markdown(tmp_path / "example.md")
    word = tmp_path / "original.docx"
    Document().save(word)
    # Existing binary target is never touched by unsupported legacy output.
    binary = tmp_path / "legacy.doc"
    content = bytes.fromhex("D0CF11E0A1B11AE1") + b"original"
    binary.write_bytes(content)
    with pytest.raises(ConversionError, match="Unsupported conversion path"):
        converter.convert_file(word, binary)
    assert binary.read_bytes() == content


def test_txt_to_markdown_agent_ready_preserves_code_and_paths(tmp_path: Path) -> None:
    source = tmp_path / "instruction.txt"
    source.write_text(
        "1. Deployment steps\n"
        "Use C:\\Users\\Siri\\project\n"
        "```powershell\n"
        "Get-ChildItem C:\\Users\\Siri\\project\n"
        "```\n",
        encoding="utf-8",
    )
    target = tmp_path / "instruction.md"
    result = DocumentConverter().convert_file(source, target, ConversionMode.AGENT_READY)
    value = target.read_text(encoding="utf-8")
    assert "# Deployment steps" in value
    assert r"C:\Users\Siri\project" in value
    assert "```powershell" in value
    assert result.warnings


def test_markdown_docx_roundtrip_preserves_headings_lists_and_table(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    source.write_text(
        "# Heading\n\n1. First\n2. Second\n\n| Key | Value |\n| --- | --- |\n| A | B |\n",
        encoding="utf-8",
    )
    docx = tmp_path / "source.docx"
    markdown = tmp_path / "roundtrip.md"
    DocumentConverter().convert_file(source, docx)
    DocumentConverter().convert_file(docx, markdown)
    value = markdown.read_text(encoding="utf-8")
    assert "Heading" in value
    assert "First" in value and "Second" in value
    assert "| Key | Value |" in value
    assert "***Key***" not in value


def test_legacy_doc_signature_is_rejected_when_file_is_not_ole(tmp_path: Path) -> None:
    invalid = tmp_path / "not-a-doc.doc"
    invalid.write_bytes(b"PK\x03\x04not-docx")
    target = tmp_path / "out.md"
    try:
        DocumentConverter().convert_file(invalid, target)
    except ValueError as error:
        assert "OLE" in str(error)
    else:
        raise AssertionError("invalid .doc signature was accepted")


def test_code_fence_language_and_whitespace_survive_docx_markdown_roundtrip(
    tmp_path: Path,
) -> None:
    source = tmp_path / "instructions.md"
    source.write_text(
        r"""# Runbook

```powershell
Get-ChildItem  C:\Users\Siri\project

Write-Output "ready"
```
""",
        encoding="utf-8",
    )
    docx = tmp_path / "instructions.docx"
    roundtrip = tmp_path / "instructions-roundtrip.md"

    converter = DocumentConverter()
    converter.convert_file(source, docx)
    paragraphs = [paragraph.text for paragraph in Document(docx).paragraphs]
    converter.convert_file(docx, roundtrip)

    assert any("Get-ChildItem  C:\\Users\\Siri\\project" in value for value in paragraphs)
    markdown = roundtrip.read_text(encoding="utf-8")
    assert "```powershell" in markdown
    assert "Get-ChildItem  C:\\Users\\Siri\\project" in markdown
    assert 'Write-Output "ready"' in markdown


def test_format_detection_and_result_lossiness(tmp_path: Path) -> None:
    assert detect_format("notes.MARKDOWN") == ConversionFormat.MARKDOWN
    assert detect_format("notes.txt") == ConversionFormat.TEXT
    assert detect_format("notes.docx") == ConversionFormat.DOCX
    assert detect_format("notes.doc", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1") == ConversionFormat.DOC
    with pytest.raises(ConversionError, match="Unsupported"):
        detect_format("notes.pdf")

    invalid_doc = tmp_path / "invalid.doc"
    invalid_doc.write_bytes(b"not an OLE file")
    with pytest.raises(ConversionError, match="OLE"):
        detect_format(invalid_doc)

    assert not ConversionResult(ConversionFormat.TEXT, ConversionFormat.MARKDOWN).lossy
    assert ConversionResult(
        ConversionFormat.DOCX, ConversionFormat.MARKDOWN, warnings=["merged table fallback"]
    ).lossy


def test_text_modes_keep_uncertain_lines_and_recognize_structure() -> None:
    faithful, faithful_warnings = txt_to_markdown("Section\r\n1. first\r\n2. second")
    assert faithful == "Section\n1. first\n2. second"
    assert faithful_warnings == []

    smart, smart_warnings = txt_to_markdown(
        "1. Deployment steps\n\nRun the command.\n\n- Keep this list\n"
        "- And this item\n\nKey\tValue\nA\tB",
        ConversionMode.AGENT_READY,
    )
    assert "# Deployment steps" in smart
    assert "- Keep this list\n- And this item" in smart
    assert "| Key | Value |" in smart and "| A | B |" in smart
    assert smart_warnings

    smart, _ = txt_to_markdown("1. First item\n2. Second item.", ConversionMode.SMART)
    assert "1. First item" in smart and "2. Second item." in smart


def test_tree_renderer_covers_structural_nodes_and_escapes_table_content() -> None:
    def text(value: str, **metadata: object) -> TextRunNode:
        return TextRunNode(NodeType.TEXT_RUN, normalized_text=value, metadata=metadata)
    simple_table = TableNode(
        NodeType.TABLE,
        children=[
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[
                    TableCellNode(NodeType.TABLE_CELL, children=[text("Name")]),
                    TableCellNode(NodeType.TABLE_CELL, children=[text("Value")]),
                ],
            ),
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[
                    TableCellNode(NodeType.TABLE_CELL, children=[text("A|B")]),
                    TableCellNode(
                        NodeType.TABLE_CELL,
                        children=[text("<script>")],
                    ),
                ],
            ),
        ],
    )
    merged_table = TableNode(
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
                                    text("x = "),
                                    InlineMathNode(
                                        NodeType.INLINE_MATH,
                                        metadata={"math": SimpleNamespace(source_text="$x^2$")},
                                        normalized_text="x^2",
                                    ),
                                ],
                            )
                        ],
                        row_span=2,
                        col_span=2,
                    ),
                    TableCellNode(NodeType.TABLE_CELL, is_merge_anchor=False),
                    TableCellNode(NodeType.TABLE_CELL, children=[text("<script>")]),
                ],
            ),
            TableRowNode(
                NodeType.TABLE_ROW,
                children=[TableCellNode(NodeType.TABLE_CELL, is_merge_anchor=False)],
            ),
        ],
    )
    tree = DocumentTree(
        [
            HeadingNode(NodeType.HEADING, children=[text("A_B")], level=3),
            ParagraphNode(
                NodeType.PARAGRAPH,
                children=[
                    text("bold", bold=True),
                    text(" "),
                    text("italic", italic=True),
                    text(" "),
                    InlineMathNode(
                        NodeType.INLINE_MATH,
                        metadata={"math": SimpleNamespace(source_text="x^2")},
                        normalized_text="x^2",
                    ),
                    text(" "),
                    LinkNode(
                        NodeType.LINK,
                        children=[text("safe link")],
                        target="https://example.test/docs",
                    ),
                    text(" "),
                    LinkNode(
                        NodeType.LINK,
                        children=[text("unsafe link")],
                        target="javascript:alert(1)",
                    ),
                ],
            ),
            QuoteNode(NodeType.QUOTE, children=[text("first\nsecond")]),
            CodeBlockNode(NodeType.CODE_BLOCK, normalized_text="literal ``` marker"),
            ListNode(
                NodeType.LIST,
                children=[
                    ListItemNode(NodeType.LIST_ITEM, children=[text("first")], metadata={"list_level": 1}),
                    ListItemNode(NodeType.LIST_ITEM, children=[text("second")], metadata={"list_level": "invalid"}),
                ],
                ordered=True,
            ),
            TableNode(NodeType.TABLE),
            simple_table,
            merged_table,
            DocumentNode(NodeType.HORIZONTAL_RULE),
            MathBlockNode(
                NodeType.MATH_BLOCK,
                metadata={"math": SimpleNamespace(source_text="E=mc^2")},
                normalized_text="E=mc^2",
            ),
        ]
    )

    warnings: list[str] = []
    markdown = tree_to_markdown(tree, warnings)

    assert "### A\\_B" in markdown
    assert "**bold** *italic* $x^2$ [safe link]" in markdown
    assert "[safe link](https://example.test/docs)" in markdown
    assert "unsafe link (`javascript:alert(1)`)" in markdown
    assert "````\nliteral ``` marker\n````" in markdown
    assert "  1. first\n2. second" in markdown
    assert r"A\|B" in markdown
    assert r"\<script\>" in markdown
    assert "&lt;script&gt;" in markdown
    assert 'rowspan="2" colspan="2"' in markdown
    assert "x = $x^2$" in markdown
    assert "$$\nE=mc^2\n$$" in markdown
    assert warnings == ["Complex table merges exported as HTML table"]


def test_file_conversion_paths_and_docx_copy(tmp_path: Path) -> None:
    converter = DocumentConverter()
    markdown = tmp_path / "brief.md"
    markdown.write_text("# Brief\n\nA **bold** note.", encoding="utf-8")
    text_output = tmp_path / "brief.txt"
    markdown_result = converter.convert_file(markdown, text_output)
    assert "Brief" in text_output.read_text(encoding="utf-8")
    assert markdown_result.output_path == text_output

    txt_source = tmp_path / "plain.txt"
    txt_source.write_text("An instruction", encoding="utf-8")
    docx_output = tmp_path / "plain.docx"
    docx_result = converter.convert_file(txt_source, docx_output)
    assert docx_result.content is None
    assert docx_result.output_path == docx_output
    assert "An instruction" in "\n".join(p.text for p in Document(docx_output).paragraphs)

    copied_docx = tmp_path / "plain-copy.docx"
    copied = converter.convert_file(docx_output, copied_docx)
    assert copied.output_path == copied_docx
    assert copied_docx.read_bytes() == docx_output.read_bytes()

    docx_text = tmp_path / "plain-from-docx.txt"
    converted_text = converter.convert_file(docx_output, docx_text)
    assert converted_text.source_format == ConversionFormat.DOCX
    assert "An instruction" in docx_text.read_text(encoding="utf-8")

    same_format = converter.convert_text("literal *markdown*", ConversionFormat.MARKDOWN, ConversionFormat.MARKDOWN)
    assert same_format.content == "literal *markdown*"
    with pytest.raises(ConversionError, match="Unsupported conversion path"):
        converter.convert_text("text", ConversionFormat.MARKDOWN, ConversionFormat.DOC)


def test_legacy_doc_local_conversion_success_and_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import cleantext_studio.converters.engine as engine

    source = tmp_path / "legacy.doc"
    source.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"fixture")
    target = tmp_path / "legacy.md"

    monkeypatch.setattr(engine.shutil, "which", lambda _name: "soffice")

    def fake_convert(arguments: list[str], **_options: object) -> SimpleNamespace:
        output_directory = Path(arguments[arguments.index("--outdir") + 1])
        output = Document()
        output.add_paragraph("converted from DOC")
        output.save(output_directory / "legacy.docx")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(engine.subprocess, "run", fake_convert)
    converted = DocumentConverter().convert_file(source, target)
    assert converted.source_format == ConversionFormat.DOC
    assert "converted from DOC" in target.read_text(encoding="utf-8")

    monkeypatch.setattr(engine.shutil, "which", lambda _name: None)
    with pytest.raises(LegacyDocUnavailableError, match="LibreOffice"):
        DocumentConverter().convert_file(source, tmp_path / "blocked.md")
