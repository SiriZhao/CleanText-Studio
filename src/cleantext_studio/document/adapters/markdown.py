"""Markdown source adapter preserving the original Markdown text."""

from __future__ import annotations

from pathlib import Path


class MarkdownSourceAdapter:
    source_format = "markdown"

    def read(self, path: Path) -> str:
        return path.read_text(encoding="utf-8-sig")
