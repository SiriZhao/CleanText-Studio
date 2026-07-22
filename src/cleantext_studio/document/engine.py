"""Public v1.6.0 structure-recovery entry point."""

from __future__ import annotations

from cleantext_studio.cleaners import clean_text
from cleantext_studio.models import CleanOptions, CleanResult


class SmartDocumentEngine:
    """Public entry point for the single cleaning and structure-recovery pipeline."""

    def process(self, text: str, options: CleanOptions | None = None) -> CleanResult:
        # ``clean_text`` owns the compatibility-sensitive normalization and
        # creates the canonical DocumentTree exactly once.  Keeping this entry
        # point thin prevents UI callers from running a second parser/recovery
        # pass over the cleaned string.
        return clean_text(text, options)
