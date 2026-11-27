"""Text serialization of the document AST for the existing text mode."""

from __future__ import annotations

from .ast import DocumentNode, DocumentTree, NodeType


class TextSerializer:
    def render(self, tree: DocumentTree) -> str:
        chunks: list[str] = []

        def visit(node: DocumentNode) -> None:
            if node.node_type in {NodeType.TEXT_RUN, NodeType.INLINE_MATH}:
                chunks.append(node.normalized_text)
                return
            if node.node_type == NodeType.TABLE_CELL and not bool(
                getattr(node, "is_merge_anchor", True)
            ):
                return
            if node.node_type == NodeType.MATH_BLOCK:
                chunks.append(node.normalized_text)
                chunks.append("\n")
                return
            for child in node.children:
                visit(child)
            if node.node_type in {NodeType.PARAGRAPH, NodeType.HEADING, NodeType.LIST_ITEM, NodeType.QUOTE}:
                chunks.append("\n")

        visit(tree)
        return "".join(chunks).strip()
