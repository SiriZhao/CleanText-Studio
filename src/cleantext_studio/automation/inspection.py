"""Bounded, ordered projection of the production AST. Counts cover the entire tree."""

from __future__ import annotations

from cleantext_studio.document.ast import (
    DocumentNode,
    DocumentTree,
    NodeType,
    TableCellNode,
    TableNode,
    TableRowNode,
)

from .contracts import Formula, Report, Span, Table


def _table(node: TableNode, result: Report) -> Table:
    table = Table(id=node.node_id, rows=len(node.children), columns=0, headers=[], merges=[])
    for index, row in enumerate(node.children):
        if isinstance(row, TableRowNode) and row.header:
            if len(table.headers) < 32:
                table.headers.append(index)
            else:
                result.truncated = True
        end = 0
        for cell in row.children:
            if isinstance(cell, TableCellNode):
                end = max(end, cell.column + cell.col_span)
                if cell.is_merge_anchor and (cell.row_span > 1 or cell.col_span > 1):
                    if len(table.merges) >= 32:
                        result.truncated = True
                        continue
                    table.merges.append(
                        Span(
                            row=cell.row,
                            column=cell.column,
                            rows=cell.row_span,
                            columns=cell.col_span,
                        )
                    )
        after = row.metadata.get("grid_after")
        table.columns = max(table.columns, end + (after if isinstance(after, int) else 0))
    return table


def describe(tree: DocumentTree, result: Report) -> None:
    result.blocks = [n.node_type.value for n in tree.children[:256]]
    result.truncated |= len(tree.children) > len(result.blocks)

    def walk(node: DocumentNode, table: str | None, cell: tuple[int, int] | None) -> None:
        kind = node.node_type
        result.counts[kind.value] = result.counts.get(kind.value, 0) + 1
        for warning in node.warnings:
            result.warn("structure", warning, node=node.node_id)
        if isinstance(node, TableNode):
            table, cell = node.node_id, None
            if len(result.tables) < 32:
                result.tables.append(_table(node, result))
            else:
                result.truncated = True
        elif isinstance(node, TableCellNode):
            cell = node.row, node.column
        elif kind in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}:
            math = node.metadata.get("math")
            parsed = getattr(math, "metadata", {}).get("ast") is not None
            if not parsed:
                result.warn(
                    "formula_unparsed", "Review the original expression.", node=node.node_id
                )
            expression = getattr(math, "normalized_text", None) or node.normalized_text
            if len(result.formulas) < 64:
                result.truncated |= len(expression) > 512
                result.formulas.append(
                    Formula(
                        id=node.node_id,
                        expression=expression[:512],
                        display=kind == NodeType.MATH_BLOCK,
                        parsed=parsed,
                        table=table,
                        cell=cell,
                    )
                )
            else:
                result.truncated = True
        for child in node.children:
            walk(child, table, cell)

    walk(tree, None, None)
