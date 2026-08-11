"""Public v1.6.0 structure-recovery entry point."""

from __future__ import annotations

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.document.source import SourceDocument
from cleantext_studio.document.structure_cleaner import clean_tree
from cleantext_studio.models import CleanOptions, CleanResult


class SmartDocumentEngine:
    """Public entry point for the single cleaning and structure-recovery pipeline."""

    def process(
        self,
        source: str | DocumentTree | SourceDocument,
        options: CleanOptions | None = None,
    ) -> CleanResult:
        if isinstance(source, DocumentTree):
            return self.process_tree(source, options)
        if isinstance(source, SourceDocument):
            if source.tree is not None:
                return self.process_tree(source.tree, options)
            return clean_text(source.text, options)
        return clean_text(source, options)

    def process_tree(
        self, tree: DocumentTree, options: CleanOptions | None = None
    ) -> CleanResult:
        # Keep the native tree authoritative: no AST -> text -> AST round trip.
        return clean_tree(tree, options)
