from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import CleanOptions
from .core import CleanStats, ResidualWarning, TextBlock


@dataclass(slots=True)
class DocumentSession:
    source_text: str = ""
    source_tree: object | None = None
    source_tree_valid: bool = False
    source_revision: int = 0
    source_format: str = "plain_text"
    source_blocks: list[TextBlock] = field(default_factory=list)
    local_result_text: str = ""
    result_blocks: list[TextBlock] = field(default_factory=list)
    # The structured result is intentionally kept alongside the compatibility
    # blocks so an unchanged result can be exported without reparsing text.
    document_tree: object | None = None
    structure_report: dict[str, int] = field(default_factory=dict)
    edited_result_text: str = ""
    cleaning_options: CleanOptions = field(default_factory=CleanOptions)
    cleaning_stats: CleanStats | None = None
    residual_warnings: list[ResidualWarning] = field(default_factory=list)
    source_modified: bool = False
    result_modified: bool = False
    result_outdated: bool = False
    current_file: Path | None = None
    encoding: str = "UTF-8"
    source_encoding: str = "UTF-8"
    processing_state: str = "idle"
