from __future__ import annotations

from pathlib import Path

from charset_normalizer import from_bytes

from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.source import SourceDocument


class UnsupportedFileTypeError(ValueError):
    def __init__(self, suffix: str) -> None:
        self.code = "unsupported_file_type"
        self.params = {"suffix": suffix}
        super().__init__(self.code)


class FileTooLargeError(ValueError):
    def __init__(self, size: int, max_mb: int) -> None:
        self.code = "file_too_large"
        self.params = {"size": size, "max": max_mb}
        super().__init__(self.code)


class EncodingDetectionError(UnicodeError):
    code = "encoding_detection_failed"
    params: dict[str, object] = {}

    def __init__(self) -> None:
        super().__init__(self.code)


def import_file(path: Path, max_mb: int = 20) -> str:
    if path.stat().st_size > max_mb * 1024 * 1024:
        raise FileTooLargeError(path.stat().st_size, max_mb)
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".markdown"}:
        match = from_bytes(path.read_bytes()).best()
        if match is None:
            raise EncodingDetectionError()
        return str(match)
    if suffix == ".docx":
        return DocxSourceAdapter().read(path)
    raise UnsupportedFileTypeError(suffix)


def import_source(path: Path, max_mb: int = 20) -> SourceDocument:
    """Return the authoritative source object, including native DOCX trees."""

    if path.stat().st_size > max_mb * 1024 * 1024:
        raise FileTooLargeError(path.stat().st_size, max_mb)
    suffix = path.suffix.lower()
    if suffix == ".docx":
        adapter = DocxSourceAdapter()
        tree = adapter.read_tree(path)
        text = adapter._tree_text(tree)
        return SourceDocument(text, adapter.source_format, path.name, tree, path)
    if suffix in {".txt", ".md", ".markdown"}:
        match = from_bytes(path.read_bytes()).best()
        if match is None:
            raise EncodingDetectionError()
        return SourceDocument(
            str(match),
            "markdown" if suffix in {".md", ".markdown"} else "plain_text",
            path.name,
            source_path=path,
            encoding=str(match.encoding or "UTF-8"),
        )
    raise UnsupportedFileTypeError(suffix)
