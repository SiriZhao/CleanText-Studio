from pathlib import Path

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import DocumentNode, NodeType

FIXTURE = Path("tests/fixtures/v1.6.0/opinion-dynamics-source.txt")


def _walk(node: DocumentNode):
    yield node
    for child in node.children:
        yield from _walk(child)


def test_opinion_dynamics_tables_keep_exact_dimensions_and_formula_parents() -> None:
    result = clean_text(FIXTURE.read_text(encoding="utf-8"))
    assert result.document_tree is not None
    tables = [node for node in result.document_tree.children if node.node_type == NodeType.TABLE]
    dimensions = [
        [len(table.children), max(len(row.children) for row in table.children)] for table in tables
    ]
    table_math = [
        node
        for node in _walk(result.document_tree)
        if node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
        and getattr(node.metadata["source_math_node"], "table_id", None)
    ]

    assert dimensions == [[3, 3], [6, 5], [6, 4]]
    assert len(table_math) == 18
    assert all(node.metadata["source_math_node"].row_index is not None for node in table_math)
    assert all(node.metadata["source_math_node"].column_index is not None for node in table_math)


def test_opinion_dynamics_formula_bearing_headers_are_not_empty() -> None:
    result = clean_text(FIXTURE.read_text(encoding="utf-8"))
    assert result.document_tree is not None
    tables = [node for node in result.document_tree.children if node.node_type == NodeType.TABLE]
    header_text = [[cell.normalized_text for cell in table.children[0].children] for table in tables]

    assert header_text[0][1:] == [
        r"低算法增益($\alpha=0.1$)",
        r"高算法增益($\alpha=0.6$)",
    ]
    assert header_text[1] == [
        r"$\varepsilon$",
        r"$\alpha=0$ (无算法)",
        r"$\alpha=0.3$",
        r"$\alpha=0.6$",
        r"$\alpha=0.9$",
    ]
    assert header_text[2] == [
        r"$\sigma$",
        r"最终感染峰位置 $\theta_I^*$",
        r"方差 $Var_I$",
        r"康复者占比 $R(\infty)$",
    ]
