"""Conservative structural recovery over the unified AST."""

from __future__ import annotations

from .ast import DocumentNode, DocumentTree, HeadingNode, NodeType


class StructureRecoveryEngine:
    """Normalize only recoverable hierarchy; never reorder document nodes."""

    def recover(self, tree: DocumentTree) -> DocumentTree:
        previous_heading = 0
        repaired = 0
        for node in tree.children:
            if isinstance(node, HeadingNode):
                target = max(1, min(node.level, previous_heading + 1 if previous_heading else 1))
                if target != node.level:
                    node.warnings.append(f"heading level recovered: {node.level}->{target}")
                    node.level = target
                    repaired += 1
                previous_heading = node.level
        tree.metadata["structure_repairs"] = repaired
        return tree

    @staticmethod
    def report(tree: DocumentTree) -> dict[str, int]:
        counts = {kind.value: 0 for kind in NodeType}

        def visit(node: DocumentNode) -> None:
            counts[node.node_type.value] += 1
            for child in node.children:
                visit(child)

        visit(tree)
        repairs = tree.metadata.get("structure_repairs", 0)
        counts["repairs"] = repairs if isinstance(repairs, int) else 0
        return counts
