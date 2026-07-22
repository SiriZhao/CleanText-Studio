"""Renderer facade that keeps preview, OMML and fallback output on one AST."""

from __future__ import annotations

import html
from typing import Any

from .ast import FormulaNode
from .renderers import PreviewFormulaRenderer, UnicodeFormulaRenderer, WordOMMLRenderer


class MathRenderService:
    """Render one parsed formula without reparsing its source text."""

    def render_preview_svg(self, math_ast: FormulaNode, node_id: str = "") -> str:
        return self._svg(UnicodeFormulaRenderer().render(math_ast), node_id)

    def render_preview_html(self, math_ast: FormulaNode) -> str:
        return PreviewFormulaRenderer().render(math_ast)

    def render_omml(
        self, math_ast: FormulaNode, *, display: bool = False, node_id: str = ""
    ) -> Any:
        # The node ID belongs in the external parity manifest. Adding a custom
        # attribute to OMML would make the Word package schema-invalid.
        del node_id
        return WordOMMLRenderer().render(math_ast, display=display)

    def render_fallback_svg(self, source_latex: str, node_id: str = "") -> str:
        return self._svg(source_latex, node_id)

    @staticmethod
    def _svg(text: str, node_id: str) -> str:
        safe_text = html.escape(text)
        safe_id = html.escape(node_id, quote=True)
        width = max(240, min(2400, 24 + len(text) * 11))
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="48" '
            f'viewBox="0 0 {width} 48" data-math-node-id="{safe_id}">'
            '<text x="12" y="31" font-family="Cambria Math,serif" font-size="20" '
            f'fill="currentColor">{safe_text}</text></svg>'
        )
