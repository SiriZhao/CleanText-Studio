from pathlib import Path

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import DocumentNode, NodeType
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.math import MathSpanScanner

FIXTURE = Path("tests/fixtures/v1.6.0/opinion-dynamics-source.txt")


def _walk(node: DocumentNode):
    yield node
    for child in node.children:
        yield from _walk(child)


def test_opinion_dynamics_roundtrip_preserves_every_math_node_in_order() -> None:
    source = FIXTURE.read_text(encoding="utf-8")
    source_ids = [span.node_id for span in MathSpanScanner().scan(source)]
    result = clean_text(source)
    assert result.document_tree is not None
    output_nodes = [
        node
        for node in _walk(result.document_tree)
        if node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
    ]
    output_ids = [node.node_id for node in output_nodes]

    assert output_ids == source_ids
    assert len(output_ids) == len(set(output_ids)) == 172
    assert result.structure_report["dropped_math_nodes"] == 0
    assert result.structure_report["duplicated_math_nodes"] == 0


def test_opinion_dynamics_preview_uses_bound_math_node_ids_without_markers() -> None:
    result = clean_text(FIXTURE.read_text(encoding="utf-8"))
    assert result.document_tree is not None
    preview = PreviewRenderer().render(result.document_tree)

    assert preview.count('data-math-node-id="math-') == 172
    assert "[公式解析失败]" not in preview
    assert "CTSMATH" not in preview
    assert "<<<CTS_MATH" not in preview
