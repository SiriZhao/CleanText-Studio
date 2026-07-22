from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import NodeType, TableNode
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.math import FormulaParser, WordOMMLRenderer

FIXTURE = Path("tests/fixtures/v1.6.0/complex_multilingual_document.md")


def test_complex_user_fixture_has_a_stable_document_tree() -> None:
    result = clean_text(FIXTURE.read_text(encoding="utf-8"))
    tree = result.document_tree
    assert tree is not None
    assert result.structure_report["table"] == result.stats.tables_detected
    assert result.structure_report["inline_math"] + result.structure_report["math_block"] >= 13
    assert any(isinstance(node, TableNode) for node in tree.children)


def test_ast_preview_and_docx_share_formula_nodes(tmp_path: Path) -> None:
    result = clean_text("标题\n\n表格前公式 $E=mc^2$。\n\n$$\\frac{a}{b}$$")
    tree = result.document_tree
    assert tree is not None
    preview = PreviewRenderer().render(tree)
    assert "\\frac" not in preview
    path = tmp_path / "parity.docx"
    export_docx_tree(tree, path)
    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    assert "<m:oMath" in xml
    assert "\\frac" not in xml


def test_table_formula_order_is_not_reordered() -> None:
    result = clean_text("正文\n\n| A | B |\n| --- | --- |\n| a | $E=mc^2$ |\n\n$$x^2$$\n\n解释")
    tree = result.document_tree
    assert tree is not None
    kinds = [node.node_type for node in tree.children]
    assert kinds.index(NodeType.TABLE) < kinds.index(NodeType.MATH_BLOCK)
    assert kinds.index(NodeType.MATH_BLOCK) < len(kinds) - 1


def test_malformed_formula_is_retained_as_a_fallback_node() -> None:
    result = clean_text("公式：$\\frac{x}{$")
    assert "\\frac{x}{" in result.text
    assert any(
        run.math is not None and any("unclosed" in warning for warning in run.math.warnings)
        for block in result.blocks
        for run in block.runs
    )


def test_extended_accent_and_partial_commands_stay_native_in_omml() -> None:
    formula = FormulaParser().parse(r"\underline{\partial f}+\overline{x}")
    xml = etree.tostring(WordOMMLRenderer().render(formula), encoding="unicode")
    assert "m:bar" in xml
    assert "∂" in xml
    assert r"\partial" not in xml
