"""Conservative structural recovery over the unified AST."""

from __future__ import annotations

from .ast import DocumentNode, DocumentTree, HeadingNode, ListNode, NodeType, TableNode


class StructureRecoveryEngine:
    """Normalize only recoverable hierarchy; never reorder document nodes."""

    def recover(self, tree: DocumentTree) -> DocumentTree:
        previous_heading = 0
        repaired = 0
        warning_count = 0
        for node in tree.children:
            if isinstance(node, HeadingNode):
                target = max(1, min(node.level, previous_heading + 1 if previous_heading else 1))
                if target != node.level:
                    node.warnings.append(f"heading level recovered: {node.level}->{target}")
                    node.level = target
                    repaired += 1
                previous_heading = node.level
                confidence = node.metadata.get("heading_confidence")
                if isinstance(confidence, float) and confidence < 0.58:
                    node.warnings.append("low_confidence_heading")
                    warning_count += 1
            elif isinstance(node, ListNode):
                for item in node.children:
                    level = item.metadata.get("list_level", 0)
                    if not isinstance(level, int) or level < 0:
                        item.metadata["list_level"] = 0
                        item.warnings.append("invalid_list_level")
                        repaired += 1
            elif isinstance(node, TableNode):
                confidence = node.metadata.get("confidence", 1.0)
                if isinstance(confidence, float) and confidence < 0.8:
                    node.warnings.append("low_confidence_table")
                    warning_count += 1
        tree.metadata["structure_repairs"] = repaired
        tree.metadata["structure_warnings"] = warning_count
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
