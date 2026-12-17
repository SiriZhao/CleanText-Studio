"""Production DOCX→AST→clean→DOCX checks against independent package XML."""

from __future__ import annotations

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.converters.engine import DocumentConverter, tree_to_markdown
from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.adapters.docx_package import UnsafeDocxError
from cleantext_studio.document.ast import NodeType
from cleantext_studio.document.engine import SmartDocumentEngine
from cleantext_studio.document.renderers.preview import PreviewRenderer
from cleantext_studio.exporters import export_docx_tree, export_txt
from cleantext_studio.math import OMMLConverter

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def _xml(path: Path):
    with ZipFile(path) as package:
        assert package.testzip() is None
        return etree.fromstring(package.read("word/document.xml"))


def _link(paragraph: Paragraph, target: str, label: str) -> None:
    link = OxmlElement("w:hyperlink")
    rid = paragraph.part.relate_to(target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
    link.set(qn("r:id"), rid)
    link.append(paragraph.add_run(label)._r)
    paragraph._p.append(link)


def _math(source: str, *, display: bool = False):
    result = OMMLConverter().convert(source, display=display)
    assert result.converted and result.element is not None, result.warning
    return result.element


def test_native_projection_clean_preview_edit_and_reopen(tmp_path: Path) -> None:
    source, output = tmp_path / "source.docx", tmp_path / "result.docx"
    word = Document()
    word.styles.add_style("InlineCode", WD_STYLE_TYPE.CHARACTER)
    title = word.add_paragraph("A  ★ ")
    title.add_run("RESULT").bold = True
    title.add_run(" test")
    word.add_paragraph()._p.append(_math(r"\sqrt[3]{x^2}", display=True))
    table = word.add_table(rows=2, cols=3)
    anchor = table.cell(0, 0).merge(table.cell(1, 1))
    paragraph = anchor.paragraphs[0]
    paragraph.add_run("值 ")
    paragraph._p.append(_math(r"\sum_{i=1}^{n}\frac{x_i^2}{\sqrt[3]{1+x_i}}"))
    paragraph.add_run(" = ")
    paragraph.add_run("x  = '$a$'", style="InlineCode")
    _link(anchor.add_paragraph(), "https://example.org/a?q=1&n=2", "说明")
    table.cell(0, 2).text = "الوحدة"
    table.cell(1, 2).text = "kg"
    word.add_paragraph("after")
    word.save(source)

    original = DocxSourceAdapter().read_tree(source)
    result = SmartDocumentEngine().process_tree(original)
    tree = result.document_tree
    assert tree is not None
    assert result.stats.formulas_detected == 2
    assert result.stats.inline_formulas_detected == result.stats.display_formulas_detected == 1
    assert result.structure_report["table_math_nodes"] == 1
    assert result.text.startswith("A RESULT test\n√[3](x^(2))\n值 ∑")
    assert "x  = '$a$'" in result.text
    assert SmartDocumentEngine().process_tree(tree).text == result.text
    assert original.children[0].normalized_text == "A  ★ RESULT test"
    preview = PreviewRenderer().render(tree)
    assert preview.count("data-math-node-id=") == 2
    assert 'rowspan="2" colspan="2"' in preview
    assert "<sup>3</sup>√" in preview
    assert "https://example.org/a?q=1&amp;n=2" in preview
    assert "<code>x  = " in preview
    markdown = tree_to_markdown(tree)
    assert "$$\n\\sqrt[3]{x^{2}}\n$$" in markdown
    assert r"$\sum_{i=1}^{n}{\frac{x_{i}^{2}}{\sqrt[3]{1+x_{i}}}}$" in markdown
    assert '</code><br><a href="https://example.org/a?q=1&amp;n=2"' in markdown

    cell = tree.children[2].children[0].children[0]
    cell.children[0].children[0].normalized_text = "修订 "
    export_docx_tree(tree, output)
    root = _xml(output)
    assert root.xpath("//w:gridSpan/@w:val", namespaces=NS) == ["2", "2"]
    assert len(root.xpath("//w:vMerge", namespaces=NS)) == 2
    assert len(root.xpath("//m:oMath", namespaces=NS)) == 2
    assert root.xpath("//m:oMathPara//m:deg//m:t/text()", namespaces=NS) == ["3"]
    assert root.xpath("//w:tc//m:nary/m:e/m:f/m:num/m:sSubSup/m:sub//m:t/text()", namespaces=NS) == ["i"]
    assert root.xpath("//w:tc//m:nary/m:e/m:f/m:den/m:rad/m:deg//m:t/text()", namespaces=NS) == ["3"]
    assert root.xpath("//w:hyperlink/w:r/w:t/text()", namespaces=NS) == ["说明"]
    assert not root.xpath("//w:drawing", namespaces=NS)
    reopened = Document(output)
    assert reopened.paragraphs[0].text == "A RESULT test"
    assert reopened.tables[0].cell(1, 2).text == "kg"
    restored = DocxSourceAdapter().read_tree(output)
    assert tree_to_markdown(restored) == markdown.replace("值 ", "修订 ")


def test_nested_table_keeps_its_position_and_formula(tmp_path: Path) -> None:
    word = Document()
    cell = word.add_table(rows=1, cols=1).cell(0, 0)
    cell.text = "before"
    inner = cell.add_table(rows=1, cols=2)
    inner.cell(0, 0).text = "物理"
    inner.cell(0, 1).paragraphs[0]._p.append(_math(r"\frac{E}{c^2}"))
    cell.paragraphs[-1].add_run("after")
    path = tmp_path / "nested.docx"
    word.save(path)
    tree = DocxSourceAdapter().read_tree(path)
    warnings: list[str] = []
    markdown = tree_to_markdown(tree, warnings)
    assert any("nested_table_as_html" in warning for warning in warnings)
    assert markdown.count("<table>") == 2
    assert markdown.index("before") < markdown.index(r"\frac{E}{c^{2}}") < markdown.index("after")
    target = tmp_path / "output.docx"
    export_docx_tree(tree, target)
    assert _xml(target).xpath("//w:tc/w:tbl//m:f/m:num//m:t/text()", namespaces=NS) == ["E"]
    reopened = DocxSourceAdapter().read_tree(target)
    assert [node.node_type for node in reopened.children[0].children[0].children[0].children] == [
        NodeType.PARAGRAPH, NodeType.TABLE, NodeType.PARAGRAPH,
    ]
    assert tree_to_markdown(reopened) == markdown


def test_html_grid_has_one_physical_continuation_per_row(tmp_path: Path) -> None:
    source = (
        '<table><tr><th rowspan="3" colspan="2">A</th><th>B</th></tr>'
        r"<tr><td>$\frac{1}{x}$</td></tr><tr><td>Z</td></tr></table>"
    )
    target = tmp_path / "grid.docx"
    export_docx_tree(clean_text(source).document_tree, target)
    root = _xml(target)
    assert root.xpath("//w:gridSpan/@w:val", namespaces=NS) == ["2"] * 3
    assert len(root.xpath("//w:tc", namespaces=NS)) == 6
    assert root.xpath("//w:tr[2]/w:tc[2]//m:f/m:den//m:t/text()", namespaces=NS) == ["x"]
    table = DocxSourceAdapter().read_tree(target).children[0]
    assert table.children[0].children[0].row_span == 3
    assert table.children[2].children[1].column == 2
    assert Document(target).tables[0].cell(2, 2).text == "Z"


def test_unknown_omml_retains_source_and_does_not_become_fake_math(tmp_path: Path) -> None:
    source = tmp_path / "unsupported.docx"
    word = Document()
    word.add_paragraph("before")
    math = OxmlElement("m:oMath")
    math.append(OxmlElement("m:phant"))
    word.add_paragraph()._p.append(math)
    word.add_paragraph("after")
    word.save(source)
    tree = DocxSourceAdapter().read_tree(source)
    cleaned = SmartDocumentEngine().process_tree(tree)
    assert cleaned.stats.formula_warnings == 1
    assert cleaned.residuals[0].line == 2
    assert cleaned.residuals[0].block_id == tree.children[1].children[0].node_id
    assert "&lt;m:phant" in PreviewRenderer().render(tree)
    result = DocumentConverter().convert_file(source, tmp_path / "fallback.md")
    assert result.residuals[0].kind == "unsupported_omml"
    assert result.residuals[0].line == 2
    assert "<m:phant" in result.content
    target = tmp_path / "fallback.docx"
    export_docx_tree(cleaned.document_tree, target)
    assert not _xml(target).xpath("//m:oMath", namespaces=NS)
    assert "<m:phant" in Document(target).paragraphs[1].text
    assert Document(target).paragraphs[2].text == "after"


@pytest.mark.parametrize("target", [
    "file:///private.txt", "javascript:alert(1)", "//host/share", r"\\server\share",
    "https://[malformed", "https://user:password@example.org",
])
def test_unsafe_relationship_is_not_clickable(tmp_path: Path, target: str) -> None:
    source = tmp_path / "link.docx"
    word = Document()
    _link(word.add_paragraph(), target, "label")
    word.save(source)
    tree = DocxSourceAdapter().read_tree(source)
    assert "href" not in PreviewRenderer().render(tree)
    assert tree.children[0].children[0].warnings == ["docx_inactive_hyperlink"]
    output = tmp_path / "safe.docx"
    export_docx_tree(tree, output)
    assert not _xml(output).xpath("//w:hyperlink", namespaces=NS)
    assert Document(output).paragraphs[0].text == "label"


@pytest.mark.parametrize(("name", "data", "reason"), [
    ("../evil.xml", b"<a/>", "docx_part_name"),
    ("WORD/DOCUMENT.XML", b"<a/>", "docx_part_name"),
    ("customXml/data.xml", b"<!DOCTYPE x><x/>", "docx_doctype"),
    ("customXml/data.xml", "<!DOCTYPE x><x/>".encode("utf-16"), "docx_doctype"),
    ("customXml/data.xml", b"<x>", "docx_invalid_package"),
])
def test_untrusted_docx_parts_are_rejected_before_conversion(
    tmp_path: Path, name: str, data: bytes, reason: str
) -> None:
    path = tmp_path / "untrusted.docx"
    Document().save(path)
    with ZipFile(path, "a", ZIP_DEFLATED) as archive:
        archive.writestr(name, data)
    output = tmp_path / "existing.md"
    output.write_bytes(b"untouched")
    with pytest.raises(UnsafeDocxError, match=reason):
        DocumentConverter().convert_file(path, output)
    assert output.read_bytes() == b"untouched"


def test_compressed_member_and_grid_do_not_bypass_limits(tmp_path: Path) -> None:
    source = tmp_path / "oversized.docx"
    word = Document()
    word.add_table(rows=1, cols=1).cell(0, 0)._tc.grid_span = 10_000_000
    word.save(source)
    with pytest.raises(UnsafeDocxError, match="docx_grid_limit"):
        DocxSourceAdapter().read_tree(source)
    with ZipFile(source, "a", ZIP_DEFLATED) as archive, archive.open("large.xml", "w") as output:
        for _ in range(33):
            output.write(b" " * (1024 * 1024))
    assert source.stat().st_size < 1024 * 1024
    with pytest.raises(UnsafeDocxError, match="docx_xml_size_limit"):
        DocxSourceAdapter().read_tree(source)


def test_failed_text_encoding_leaves_existing_destination_intact(tmp_path: Path) -> None:
    path = tmp_path / "existing.txt"
    path.write_bytes(b"old content")
    with pytest.raises(UnicodeEncodeError):
        export_txt("中文", path, encoding="ascii")
    assert path.read_bytes() == b"old content"
    assert list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("depth", [126, 600])
def test_deep_radicals_export_as_diagnosed_literal_and_keep_surrounding_math(
    tmp_path: Path, depth: int
) -> None:
    source = r"\sqrt{" * depth + "x" + "}" * depth
    result = clean_text("before $" + source + "$ after\n\nnormal $x^2$")
    assert any(w.kind == "math:safe_fallback" and w.line == 1 for w in result.residuals)
    assert result.structure_report["degraded_nodes"] == 1
    target = tmp_path / "deep.docx"
    export_docx_tree(result.document_tree, target)
    assert len(_xml(target).xpath("//m:oMath", namespaces=NS)) == 1
    assert source in Document(target).paragraphs[0].text


def test_web_export_keeps_code_literals_and_language_across_native_reexport(tmp_path: Path) -> None:
    # Produced by the browser worker from evaluation/showcase/field-notes.md.
    source = Path("reports/showcase/web-field-notes.docx")
    adapter = DocxSourceAdapter()
    literal = 'flags = "A|B"  # $not_math$'
    assert adapter.read(source).endswith(literal)
    tree = adapter.read_tree(source)
    assert tree.children[-1].node_type == NodeType.CODE_BLOCK
    assert tree.children[-1].metadata["code_language"] == "python"
    cleaned = SmartDocumentEngine().process_tree(tree)
    assert cleaned.stats.formulas_detected == 3
    assert cleaned.stats.code_blocks_detected == 1
    target = tmp_path / "native.docx"
    export_docx_tree(cleaned.document_tree, target)
    for path in (source, target):
        markdown = DocumentConverter().read_markdown(path).content
        assert markdown.endswith("```python\n" + literal + "\n```\n")
        assert "| `a|b` |" in markdown
        assert r"$\frac{1}{\sqrt{x_{i}}}$" in markdown
        assert len(_xml(path).xpath("//m:oMath", namespaces=NS)) == 3


def test_web_code_language_style_cannot_consume_unrelated_prose(tmp_path: Path) -> None:
    word = Document()
    word.styles.add_style("CleanText Code Language", WD_STYLE_TYPE.PARAGRAPH)
    word.styles.add_style("CleanText Code", WD_STYLE_TYPE.PARAGRAPH)
    word.styles.add_style("CleanText Inline Code", WD_STYLE_TYPE.CHARACTER)
    word.add_paragraph("orphan", style="CleanText Code Language")
    word.add_paragraph().add_run("$amount$ =  1", style="CleanText Inline Code")
    word.add_paragraph("value = '$x$'\n  indent", style="CleanText Code")
    source = tmp_path / "web.docx"
    word.save(source)
    tree = DocxSourceAdapter().read_tree(source)
    assert tree.children[0].normalized_text == "orphan"
    assert tree.children[-1].metadata["code_language"] == ""
    result = SmartDocumentEngine().process_tree(tree)
    assert result.stats.formulas_detected == 0
    assert result.text == "orphan\n$amount$ =  1\nvalue = '$x$'\n  indent"
