"""Plain-text source adapter."""

from __future__ import annotations

from pathlib import Path


class PlainTextSourceAdapter:
    source_format = "plain_text"

    def read(self, path: Path) -> str:
        return path.read_text(encoding="utf-8-sig")
