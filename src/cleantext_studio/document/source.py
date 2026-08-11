"""Source adapters that preserve origin metadata before normalization."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .adapters import DocxSourceAdapter, MarkdownSourceAdapter, PlainTextSourceAdapter
from .ast import DocumentTree


@dataclass(slots=True, frozen=True)
class SourceDocument:
    text: str
    source_format: str
    name: str = ""
    tree: DocumentTree | None = None
    source_path: Path | None = None
    encoding: str = "UTF-8"
    warnings: list[str] = field(default_factory=list)
    metadata: dict[str, object] = field(default_factory=dict)

    @property
    def text_projection(self) -> str:
        return self.text


class SourceAdapter:
    def read(self, path: Path) -> SourceDocument:
        suffix = path.suffix.lower()
        if suffix == ".docx":
            docx_adapter = DocxSourceAdapter()
            tree = docx_adapter.read_tree(path)
            return SourceDocument(
                docx_adapter._tree_text(tree),
                docx_adapter.source_format,
                path.name,
                tree,
                path,
            )
        if suffix in {".md", ".markdown"}:
            markdown_adapter = MarkdownSourceAdapter()
            return SourceDocument(
                markdown_adapter.read(path),
                markdown_adapter.source_format,
                path.name,
                source_path=path,
            )
        plain_adapter = PlainTextSourceAdapter()
        return SourceDocument(
            plain_adapter.read(path),
            plain_adapter.source_format,
            path.name,
            source_path=path,
        )
