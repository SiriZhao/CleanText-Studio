"""DOCX source adapter using the established importer as a compatibility bridge."""

from __future__ import annotations

from pathlib import Path

from cleantext_studio.importers.files import import_file


class DocxSourceAdapter:
    source_format = "docx"

    def read(self, path: Path) -> str:
        return import_file(path)
