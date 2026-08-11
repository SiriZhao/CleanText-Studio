"""Typed document nodes used by preview and export adapters.

The legacy ``TextBlock`` representation remains supported at the application
boundary.  These nodes make structure explicit without breaking stable cleaner
or exporter callers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class NodeType(StrEnum):
    DOCUMENT = "document"
    SECTION = "section"
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    TEXT_RUN = "text_run"
    INLINE_MATH = "inline_math"
    MATH_BLOCK = "math_block"
    LIST = "list"
    LIST_ITEM = "list_item"
    QUOTE = "quote"
    CODE_BLOCK = "code_block"
    TABLE = "table"
    TABLE_ROW = "table_row"
    TABLE_CELL = "table_cell"
    HORIZONTAL_RULE = "horizontal_rule"
    LINK = "link"
    IMAGE = "image"
    CAPTION = "caption"
    FOOTNOTE = "footnote"
    PAGE_BREAK = "page_break"
    RAW_FALLBACK = "raw_fallback"


@dataclass(slots=True)
class DocumentNode:
    node_type: NodeType
    children: list[DocumentNode] = field(default_factory=list)
    node_id: str = ""
    source_range: tuple[int, int] = (0, 0)
    source_format: str = "plain_text"
    metadata: dict[str, object] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    original_text: str = ""
    normalized_text: str = ""

    def add(self, *nodes: DocumentNode) -> DocumentNode:
        self.children.extend(nodes)
        return self


@dataclass(slots=True)
class DocumentTree(DocumentNode):
    def __init__(self, children: list[DocumentNode] | None = None) -> None:
        DocumentNode.__init__(self, NodeType.DOCUMENT, children or [], "node-00000")


@dataclass(slots=True)
class SectionNode(DocumentNode):
    level: int = 1


@dataclass(slots=True)
class HeadingNode(DocumentNode):
    level: int = 1


@dataclass(slots=True)
class ParagraphNode(DocumentNode):
    pass


@dataclass(slots=True)
class TextRunNode(DocumentNode):
    pass


@dataclass(slots=True)
class InlineMathNode(DocumentNode):
    pass


@dataclass(slots=True)
class MathBlockNode(DocumentNode):
    pass


@dataclass(slots=True)
class ListNode(DocumentNode):
    ordered: bool = False


@dataclass(slots=True)
class ListItemNode(DocumentNode):
    pass


@dataclass(slots=True)
class QuoteNode(DocumentNode):
    pass


@dataclass(slots=True)
class CodeBlockNode(DocumentNode):
    pass


@dataclass(slots=True)
class TableNode(DocumentNode):
    pass


@dataclass(slots=True)
class TableRowNode(DocumentNode):
    header: bool = False


@dataclass(slots=True)
class TableCellNode(DocumentNode):
    row: int = 0
    column: int = 0
    alignment: str = "left"
    row_span: int = 1
    col_span: int = 1
    is_merge_anchor: bool = True
    is_merge_continuation: bool = False
    merge_origin: tuple[int, int] | None = None
    header_role: str = "data"


@dataclass(slots=True)
class HorizontalRuleNode(DocumentNode):
    pass


@dataclass(slots=True)
class LinkNode(DocumentNode):
    target: str = ""


@dataclass(slots=True)
class ImageNode(DocumentNode):
    source: str = ""


@dataclass(slots=True)
class CaptionNode(DocumentNode):
    pass


@dataclass(slots=True)
class FootnoteNode(DocumentNode):
    pass


@dataclass(slots=True)
class PageBreakNode(DocumentNode):
    pass


@dataclass(slots=True)
class RawFallbackNode(DocumentNode):
    pass
