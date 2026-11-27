import re
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import DocxRenderer
from cleantext_studio.math import MathSpanScanner

FIXTURE = Path("tests/fixtures/v1.6.0/opinion-dynamics-source.txt")
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def test_opinion_dynamics_docx_has_native_math_without_latex_residue(tmp_path: Path) -> None:
    source = FIXTURE.read_text(encoding="utf-8")
    source_ids = [span.node_id for span in MathSpanScanner().scan(source)]
    result = clean_text(source)
    assert result.document_tree is not None
    renderer = DocxRenderer()
    document = renderer.render_tree(result.document_tree)
    path = tmp_path / "opinion-dynamics.docx"
    document.save(path)

    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = etree.fromstring(xml)
    visible_text = "".join(root.xpath(".//w:t/text()", namespaces=NS))

    assert renderer.math_node_ids == source_ids
    assert renderer.formulas_as_omml == 172
    assert renderer.formulas_as_text == 0
    assert int(root.xpath("count(.//m:oMath)", namespaces=NS)) == 172
    assert "[公式解析失败]" not in visible_text
    assert not re.search(r"\\(?:frac|partial|iint|mathbb|mathcal|text|theta)\b", visible_text)
    assert "CTSMATH" not in visible_text


def test_opinion_dynamics_docx_tables_keep_exact_shape(tmp_path: Path) -> None:
    result = clean_text(FIXTURE.read_text(encoding="utf-8"))
    assert result.document_tree is not None
    document = DocxRenderer().render_tree(result.document_tree)
    path = tmp_path / "opinion-dynamics.docx"
    document.save(path)
    with ZipFile(path) as archive:
        root = etree.fromstring(archive.read("word/document.xml"))

    dimensions: list[list[int]] = []
    for table in root.xpath(".//w:tbl", namespaces=NS):
        rows = table.xpath("./w:tr", namespaces=NS)
        dimensions.append(
            [len(rows), max(len(row.xpath("./w:tc", namespaces=NS)) for row in rows)]
        )
    assert dimensions == [[3, 3], [6, 5], [6, 4]]
