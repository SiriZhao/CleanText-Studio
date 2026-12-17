"""Plain display projection of an ordered document tree, including native math."""

from .ast import DocumentNode, NodeType


def project_text(node: DocumentNode) -> str:
    if not node.children or node.node_type == NodeType.CODE_BLOCK:
        return node.normalized_text
    if node.node_type == NodeType.TABLE_ROW:
        return "\t".join(
            project_text(cell)
            for cell in node.children
            if getattr(cell, "is_merge_anchor", True)
        )
    separator = "\n" if node.node_type in {
        NodeType.DOCUMENT, NodeType.TABLE, NodeType.TABLE_CELL, NodeType.LIST
    } else ""
    return separator.join(project_text(child) for child in node.children)
