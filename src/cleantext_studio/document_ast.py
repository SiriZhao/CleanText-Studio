"""Compatibility document AST shared by structured renderers.

The cleaner's ``TextBlock`` model is established public behaviour.  This
module adds an explicit document-node view without changing that output: the
DOCX renderer can now reason about paragraphs, tables and display math as
distinct nodes rather than re-detecting structures from strings.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from cleantext_studio.models import InlineRun, MathBlockData, TableData, TextBlock, TextBlockType


@dataclass(slots=True)
class DocumentNode:
    block: TextBlock


@dataclass(slots=True)
class ParagraphNode(DocumentNode):
    runs: list[InlineRun] = field(default_factory=list)


@dataclass(slots=True)
class HeadingNode(ParagraphNode):
    level: int = 1


@dataclass(slots=True)
class TableNode(DocumentNode):
    table: TableData | None = None


@dataclass(slots=True)
class MathBlockNode(DocumentNode):
    math: MathBlockData | None = None


@dataclass(slots=True)
class InlineMathNode:
    math: MathBlockData


@dataclass(slots=True)
class CodeBlockNode(DocumentNode):
    pass


@dataclass(slots=True)
class ListNode(ParagraphNode):
    ordered: bool = False


@dataclass(slots=True)
class QuoteNode(ParagraphNode):
    pass


@dataclass(slots=True)
class DocumentAst:
    nodes: list[DocumentNode]

    @classmethod
    def from_blocks(cls, blocks: list[TextBlock]) -> DocumentAst:
        nodes: list[DocumentNode] = []
        for block in blocks:
            if block.type == TextBlockType.TABLE and block.table is not None:
                nodes.append(TableNode(block, block.table))
            elif block.math is not None:
                nodes.append(MathBlockNode(block, block.math))
            elif block.type == TextBlockType.CODE:
                nodes.append(CodeBlockNode(block))
            elif block.type in {TextBlockType.LIST_ITEM, TextBlockType.ORDERED_LIST_ITEM}:
                nodes.append(ListNode(block, list(block.runs), block.type == TextBlockType.ORDERED_LIST_ITEM))
            elif block.type == TextBlockType.QUOTE:
                nodes.append(QuoteNode(block, list(block.runs)))
            elif block.type.value.startswith("heading") or block.type == TextBlockType.TITLE:
                level = block.heading_level or (1 if block.type != TextBlockType.HEADING_2 else 2)
                nodes.append(HeadingNode(block, list(block.runs), level))
            else:
                nodes.append(ParagraphNode(block, list(block.runs)))
        return cls(nodes)
