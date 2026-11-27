from __future__ import annotations

from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.document.serializer import TextSerializer


class AstTextRenderer:
    def render(self, tree: DocumentTree) -> str:
        return TextSerializer().render(tree)
