from __future__ import annotations

import re
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import DocxRenderer
from cleantext_studio.math import MathParseStatus, MathSpanScanner

FIXTURE = Path("tests/fixtures/math_semantics_complex.md")
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def _text(element: etree._Element) -> str:
    return "".join(element.itertext()).replace(" ", "")


def test_complex_math_fixture_is_native_and_semantically_owned(tmp_path: Path) -> None:
    source = FIXTURE.read_text(encoding="utf-8")
    spans = MathSpanScanner().scan(source)
    result = clean_text(source)
    assert result.document_tree is not None
    assert len(spans) == result.stats.formulas_detected
    assert all(span.parse_status == MathParseStatus.NATIVE_AST for span in spans)

    renderer = DocxRenderer()
    document = renderer.render_tree(result.document_tree)
    path = tmp_path / "math-semantics-complex.docx"
    document.save(path)
    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = etree.fromstring(xml)

    assert renderer.formulas_as_omml == len(spans)
    assert renderer.formulas_as_text == 0
    assert int(root.xpath("count(.//m:oMath)", namespaces=NS)) == len(spans)

    naries = root.xpath(".//m:nary", namespaces=NS)
    limits = root.xpath(".//m:func[m:fName//m:limLow]", namespaces=NS)
    expected_naries = sum(source.count(command) for command in (r"\sum", r"\prod", r"\int", r"\iint"))
    assert len(naries) == expected_naries
    assert len(limits) == source.count(r"\lim")
    assert all(_text(nary.xpath("./m:e", namespaces=NS)[0]) for nary in naries)
    assert all(_text(limit.xpath("./m:e", namespaces=NS)[0]) for limit in limits)

    assert not root.xpath(
        ".//m:sSub[m:e//m:t[normalize-space(.)='lim']]", namespaces=NS
    )
    assert root.xpath(".//w:tc//m:nary", namespaces=NS)
    assert root.xpath(".//w:tc//m:func[m:fName//m:limLow]", namespaces=NS)

    visible = "".join(root.xpath(".//w:t/text() | .//m:t/text()", namespaces=NS))
    assert not re.search(
        r"\\(?:lim|sum|prod|int|iint|frac|sin|log|bar|begin|end)\b",
        visible,
    )
    assert "CTSMATH" not in visible


def test_specific_limit_sum_and_integral_xml_contracts(tmp_path: Path) -> None:
    source = """$$
\\lim_{n\\to\\infty}\\frac{1}{n}H(X_1,\\ldots,X_n)
$$

$$
\\sum_{i=1}^{N}x_i
$$

$$
\\int_0^1x^2\\,dx
$$"""
    result = clean_text(source)
    renderer = DocxRenderer()
    document = renderer.render(result.blocks)
    path = tmp_path / "semantic-contracts.docx"
    document.save(path)
    with ZipFile(path) as archive:
        root = etree.fromstring(archive.read("word/document.xml"))

    limit = root.xpath(".//m:func[m:fName/m:limLow]", namespaces=NS)[0]
    assert _text(limit.xpath("./m:fName/m:limLow/m:e", namespaces=NS)[0]) == "lim"
    assert _text(limit.xpath("./m:fName/m:limLow/m:lim", namespaces=NS)[0]) == "n→∞"
    assert _text(limit.xpath("./m:e", namespaces=NS)[0]).startswith("1nH")

    by_symbol = {
        nary.xpath("./m:naryPr/m:chr/@m:val", namespaces=NS)[0]: nary
        for nary in root.xpath(".//m:nary", namespaces=NS)
    }
    summation = by_symbol["∑"]
    assert _text(summation.xpath("./m:sub", namespaces=NS)[0]) == "i=1"
    assert _text(summation.xpath("./m:sup", namespaces=NS)[0]) == "N"
    assert _text(summation.xpath("./m:e", namespaces=NS)[0]) == "xi"
    integral = by_symbol["∫"]
    assert _text(integral.xpath("./m:sub", namespaces=NS)[0]) == "0"
    assert _text(integral.xpath("./m:sup", namespaces=NS)[0]) == "1"
    assert _text(integral.xpath("./m:e", namespaces=NS)[0]) == "x2dx"


def test_docx_renderer_reuses_the_document_tree_math_ast() -> None:
    result = clean_text("Inline $\\sum_{i=1}^{N}x_i$ and display:\n\n$$\\lim_{n\\to\\infty}f_n(x)$$")
    assert result.document_tree is not None
    renderer = DocxRenderer()

    def unexpected_reparse(_source: str) -> object:
        raise AssertionError("DOCX exporter reparsed an authoritative math AST")

    renderer.math_converter.parser.parse = unexpected_reparse  # type: ignore[method-assign]
    document = renderer.render_tree(result.document_tree)
    xml = etree.fromstring(document._element.xml.encode("utf-8"))
    assert xml.xpath(".//m:nary", namespaces=NS)
    assert xml.xpath(".//m:func[m:fName//m:limLow]", namespaces=NS)
