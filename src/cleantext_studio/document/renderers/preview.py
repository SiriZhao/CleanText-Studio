"""Safe local rich-text preview built from the same document AST as export."""

from __future__ import annotations

import html

from cleantext_studio.math import MathRenderService

from ..ast import DocumentNode, DocumentTree, NodeType
from ..links import safe_hyperlink


class PreviewRenderer:
    def __init__(self) -> None:
        self.math_renderer = MathRenderService()

    def render(self, tree: DocumentTree) -> str:
        return "".join(self._node(node) for node in tree.children)

    def _node(self, node: DocumentNode) -> str:
        if node.node_type == NodeType.TEXT_RUN:
            text = html.escape(node.normalized_text)
            return f"<code>{text}</code>" if node.metadata.get("code") else text
        if node.node_type == NodeType.INLINE_MATH:
            math = node.metadata.get("math")
            ast = getattr(math, "metadata", {}).get("ast") if math is not None else None
            body = (
                self.math_renderer.render_preview_html(ast)
                if ast is not None
                else html.escape(node.normalized_text)
            )
            node_id = html.escape(node.node_id, quote=True)
            return f'<span data-math-node-id="{node_id}">{body}</span>'
        if node.node_type == NodeType.MATH_BLOCK:
            math = node.metadata.get("math")
            ast = getattr(math, "metadata", {}).get("ast") if math is not None else None
            body = (
                self.math_renderer.render_preview_html(ast)
                if ast is not None
                else html.escape(node.normalized_text)
            )
            node_id = html.escape(node.node_id, quote=True)
            return (
                f'<div data-math-node-id="{node_id}" '
                f'style="text-align:center;margin:10px 0">{body}</div>'
            )
        body = "".join(self._node(child) for child in node.children)
        if node.node_type == NodeType.HEADING:
            level = min(max(getattr(node, "level", 1), 1), 6)
            return f"<h{level}>{body}</h{level}>"
        if node.node_type == NodeType.PARAGRAPH:
            return f"<p>{body}</p>"
        if node.node_type == NodeType.QUOTE:
            return f"<blockquote>{body}</blockquote>"
        if node.node_type == NodeType.CODE_BLOCK:
            return f"<pre>{html.escape(node.normalized_text)}</pre>"
        if node.node_type == NodeType.LIST:
            tag = "ol" if getattr(node, "ordered", False) else "ul"
            return f"<{tag}>{body}</{tag}>"
        if node.node_type == NodeType.LIST_ITEM:
            return f"<li>{body}</li>"
        if node.node_type == NodeType.TABLE:
            return f'<table data-node-id="{html.escape(node.node_id)}">{body}</table>'
        if node.node_type == NodeType.TABLE_ROW:
            return f"<tr>{body}</tr>"
        if node.node_type == NodeType.TABLE_CELL:
            if not bool(getattr(node, "is_merge_anchor", True)):
                return ""
            tag = "th" if bool(node.metadata.get("header")) else "td"
            attributes = []
            row_span = int(getattr(node, "row_span", 1))
            col_span = int(getattr(node, "col_span", 1))
            if row_span > 1:
                attributes.append(f'rowspan="{row_span}"')
            if col_span > 1:
                attributes.append(f'colspan="{col_span}"')
            suffix = f" { ' '.join(attributes)}" if attributes else ""
            return f"<{tag}{suffix}>{body}</{tag}>"
        if node.node_type == NodeType.HORIZONTAL_RULE:
            return "<hr>"
        if node.node_type == NodeType.LINK:
            target = str(getattr(node, "target", ""))
            if not safe_hyperlink(target):
                return body
            return f'<a href="{html.escape(target, quote=True)}">{body}</a>'
        return body
