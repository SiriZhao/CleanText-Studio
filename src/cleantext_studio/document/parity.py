"""Node-level preview/DOCX parity records for verification and diagnostics."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .ast import DocumentNode, DocumentTree, NodeType


@dataclass(slots=True, frozen=True)
class ParityRecord:
    node_id: str
    parent_id: str | None
    node_type: str
    preview_output: str
    docx_output: str
    degraded: bool
    degradation_reason: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


PREVIEW_TYPES = {
    NodeType.DOCUMENT: "document",
    NodeType.HEADING: "heading",
    NodeType.PARAGRAPH: "paragraph",
    NodeType.TEXT_RUN: "text",
    NodeType.INLINE_MATH: "inline-math-html",
    NodeType.MATH_BLOCK: "display-math-html",
    NodeType.LIST: "list",
    NodeType.LIST_ITEM: "list-item",
    NodeType.QUOTE: "blockquote",
    NodeType.CODE_BLOCK: "preformatted",
    NodeType.TABLE: "table",
    NodeType.TABLE_ROW: "table-row",
    NodeType.TABLE_CELL: "table-cell",
    NodeType.LINK: "anchor",
    NodeType.HORIZONTAL_RULE: "rule",
    NodeType.RAW_FALLBACK: "fallback-text",
}

DOCX_TYPES = {
    NodeType.DOCUMENT: "word-document",
    NodeType.HEADING: "styled-paragraph",
    NodeType.PARAGRAPH: "paragraph",
    NodeType.TEXT_RUN: "word-run",
    NodeType.INLINE_MATH: "m:oMath",
    NodeType.MATH_BLOCK: "m:oMathPara",
    NodeType.LIST: "word-numbering",
    NodeType.LIST_ITEM: "numbered-paragraph",
    NodeType.QUOTE: "quote-paragraph",
    NodeType.CODE_BLOCK: "code-paragraph",
    NodeType.TABLE: "w:tbl",
    NodeType.TABLE_ROW: "w:tr",
    NodeType.TABLE_CELL: "w:tc",
    NodeType.LINK: "w:hyperlink",
    NodeType.HORIZONTAL_RULE: "paragraph-border",
    NodeType.RAW_FALLBACK: "review-text",
}


def parity_records(tree: DocumentTree) -> list[ParityRecord]:
    records: list[ParityRecord] = []

    def visit(node: DocumentNode, parent: DocumentNode | None) -> None:
        math = node.metadata.get("math")
        missing_math_ast = (
            node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
            and getattr(math, "metadata", {}).get("ast") is None
        )
        degraded = bool(node.warnings) or node.node_type == NodeType.RAW_FALLBACK or missing_math_ast
        reason = "; ".join(node.warnings)
        if missing_math_ast and not reason:
            reason = "formula AST unavailable"
        records.append(
            ParityRecord(
                node.node_id,
                parent.node_id if parent is not None else None,
                node.node_type.value,
                PREVIEW_TYPES.get(node.node_type, "container"),
                DOCX_TYPES.get(node.node_type, "container"),
                degraded,
                reason,
            )
        )
        for child in node.children:
            visit(child, node)

    visit(tree, None)
    return records
