"""Origin-aware source adapters for the structure recovery pipeline."""

from .docx import DocxSourceAdapter
from .markdown import MarkdownSourceAdapter
from .plain_text import PlainTextSourceAdapter

__all__ = ["DocxSourceAdapter", "MarkdownSourceAdapter", "PlainTextSourceAdapter"]
