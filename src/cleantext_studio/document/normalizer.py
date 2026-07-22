"""Pre-normalization delegated to the stable cleaning pipeline."""

from __future__ import annotations

import unicodedata


class PreNormalizer:
    def normalize(self, text: str) -> str:
        return unicodedata.normalize("NFKC", text.replace("\r\n", "\n").replace("\r", "\n"))
