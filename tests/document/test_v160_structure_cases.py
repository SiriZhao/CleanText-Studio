from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

import pytest
from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.cleaners.tables import parse_table
from cleantext_studio.document.ast import ListNode, NodeType, TableNode
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.math import FormulaParser, WordOMMLRenderer
from cleantext_studio.math.protector import FormulaShield


@pytest.mark.parametrize(
    "source",
    [
        r"\frac{\partial f}{\partial x}",
        r"\overline{x+y}",
        r"\underline{abc}",
        r"\frac{1}{1+\frac{a}{b}}",
        r"\sqrt{\frac{a}{b}}",
        r"\mathbf{w}^{\top}\mathbf{x}+b",
        r"\text{Attention}(Q,K,V)=\mathrm{softmax}(\frac{QK^\top}{\sqrt{d_k}})V",
        r"\begin{aligned}a&=b+c\\d&=e-f\end{aligned}",
        r"\begin{cases}x&x\ge0\\-x&x<0\end{cases}",
        r"\begin{bmatrix}a&b\\c&d\end{bmatrix}",
    ],
)
def test_v160_supported_formulae_emit_native_omml_without_latex(source: str) -> None:
    node = FormulaParser().parse(source)
    xml = etree.tostring(WordOMMLRenderer().render(node), encoding="unicode")
    assert "<m:oMath" in xml
    assert "\\frac" not in xml


def test_formula_shield_tokens_are_unique_and_exactly_once() -> None:
    source = r"first $x^2$ and second $x^2$"
    shield = FormulaShield()
    protected, formulae = shield.protect_inline(source, offset=37)
    assert len({item.token for item in formulae}) == 2
    assert shield.restore(protected, formulae) == source
    with pytest.raises(ValueError, match="altered"):
        shield.restore(protected.replace(formulae[0].token, "BROKEN"), formulae)


def test_markdown_table_keeps_escaped_pipe_and_multiple_formulae_in_cell() -> None:
    data = parse_table(
        [
            r"Name | Value | Notes",
            r"--- | --- | ---",
            r"set | $x^2$ and $\frac{a}{b}$ | A \| B",
        ]
    )
    assert data is not None
    assert data.column_count == 3
    assert data.rows[0][2] == "A | B"
    assert sum(run.math is not None for run in data.cell_at(0, 1).runs) == 2


def test_adjacent_ordered_items_form_one_list_and_export_one_marker(tmp_path: Path) -> None:
    result = clean_text("1. First item\n2. Second item with $x^2$\n\nAfter list")
    tree = result.document_tree
    assert tree is not None
    lists = [node for node in tree.children if isinstance(node, ListNode)]
    assert len(lists) == 1
    assert len(lists[0].children) == 2
    assert all(item.node_type == NodeType.LIST_ITEM for item in lists[0].children)
    output = tmp_path / "numbering.docx"
    export_docx_tree(tree, output)
    with ZipFile(output) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    assert "1. First item" not in xml
    assert "2. Second item" not in xml
    assert 'w:val="ListNumber"' in xml


def test_formula_table_formula_order_and_cell_ownership() -> None:
    source = (
        "$$x^2$$\n\n"
        "| Label | Formula |\n| --- | --- |\n| energy | $E=mc^2$ |\n\n"
        "$$\\frac{a}{b}$$"
    )
    result = clean_text(source)
    tree = result.document_tree
    assert tree is not None
    kinds = [node.node_type for node in tree.children]
    assert kinds == [NodeType.MATH_BLOCK, NodeType.TABLE, NodeType.MATH_BLOCK]
    table = next(node for node in tree.children if isinstance(node, TableNode))
    formula_cell = table.children[1].children[1]
    assert any(
        descendant.node_type == NodeType.INLINE_MATH
        for paragraph in formula_cell.children
        for descendant in paragraph.children
    )


def test_wide_table_uses_landscape_docx_section(tmp_path: Path) -> None:
    header = "| " + " | ".join(f"C{index}" for index in range(1, 8)) + " |"
    separator = "| " + " | ".join("---" for _ in range(7)) + " |"
    values = "| " + " | ".join(f"value {index}" for index in range(1, 8)) + " |"
    result = clean_text("\n".join((header, separator, values)))
    assert result.document_tree is not None
    output = tmp_path / "wide.docx"
    export_docx_tree(result.document_tree, output)
    with ZipFile(output) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    assert '<w:pgSz w:w="15840" w:h="12240" w:orient="landscape"' in xml
    assert xml.count("<w:tc>") == 14
