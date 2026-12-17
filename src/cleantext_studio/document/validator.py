"""Structural validation that reports, rather than drops, uncertain content."""

from __future__ import annotations

from dataclasses import dataclass, field

from .ast import DocumentNode, DocumentTree, NodeType, TableNode


@dataclass(slots=True)
class StructuralValidationReport:
    valid: bool
    warnings: list[str] = field(default_factory=list)
    node_count: int = 0
    degraded_nodes: int = 0


class StructuralValidator:
    def validate(self, tree: DocumentTree) -> StructuralValidationReport:
        report = StructuralValidationReport(True)

        def visit(node: DocumentNode) -> None:
            report.node_count += 1
            if isinstance(node, TableNode) and not node.children:
                report.warnings.append("empty table node")
                report.valid = False
            if node.node_type in {NodeType.MATH_BLOCK, NodeType.INLINE_MATH} and node.warnings:
                report.degraded_nodes += 1
            for child in node.children:
                visit(child)

        visit(tree)
        return report
