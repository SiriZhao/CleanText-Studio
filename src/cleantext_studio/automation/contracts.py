"""Versioned public contract shared by the CLI and MCP stdio server."""

from __future__ import annotations

from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from cleantext_studio.converters.engine import ConversionMode
from cleantext_studio.models import CleanOptions

MAX_FILE = 20 * 1024 * 1024
MAX_TEXT = 2 * 1024 * 1024
MAX_REPLY = 128 * 1024


class Options(CleanOptions):
    model_config = ConfigDict(extra="forbid")


class Inspect(BaseModel):
    """Inspect ordered blocks, native table geometry, math inside cells and diagnostics."""

    model_config = ConfigDict(extra="forbid")
    text: str | None = Field(
        default=None, description="Inline UTF-8 document. Omit when using path."
    )
    path: str | None = Field(
        default=None, description="One .txt, .md, .markdown or .docx name under --root."
    )
    source: Literal["md", "txt"] | None = Field(
        default=None, description="Inline format. Defaults to md."
    )

    @model_validator(mode="after")
    def check_input(self) -> Self:
        if (self.path is None) == (self.text is None) or (self.path is not None and self.source):
            raise ValueError("Supply text (optionally source) or path, exclusively.")
        return self


class Clean(Inspect):
    """Apply desktop cleaning rules locally and return plain text or a new .txt file."""

    options: Options = Field(default_factory=Options)
    output: str | None = Field(
        default=None, description="New .txt name under --root. Never overwritten."
    )


class Convert(Inspect):
    """Convert via the desktop engine. For editable Word tables and equations use output='NAME.docx'."""

    output: str | None = Field(
        default=None, description="New .txt, .md or .docx name under --root."
    )
    target: Literal["txt", "md", "docx"] | None = Field(
        default=None,
        description="Inferred from output. Without output, specify txt or md for inline results.",
    )
    mode: ConversionMode = ConversionMode.FAITHFUL


class Diagnostic(BaseModel):
    code: str
    message: str
    node: str | None = None
    line: int | None = None
    column: int | None = None


class Span(BaseModel):
    row: int
    column: int
    rows: int
    columns: int


class Table(BaseModel):
    id: str
    rows: int
    columns: int
    headers: list[int]
    merges: list[Span]


class Formula(BaseModel):
    id: str
    expression: str
    display: bool
    parsed: bool
    table: str | None = None
    cell: tuple[int, int] | None = None


class Artifact(BaseModel):
    path: str
    bytes: int
    sha256: str


class Report(BaseModel):
    version: Literal[1] = 1
    ok: Literal[True] = True
    operation: Literal["clean", "inspect", "convert"]
    source: str
    target: str | None = None
    text: str | None = None
    artifact: Artifact | None = None
    counts: dict[str, int] = Field(default_factory=dict)
    changes: dict[str, int] = Field(default_factory=dict)
    blocks: list[str] = Field(default_factory=list)
    tables: list[Table] = Field(default_factory=list)
    formulas: list[Formula] = Field(default_factory=list)
    diagnostics: list[Diagnostic] = Field(default_factory=list)
    truncated: bool = False

    def warn(
        self,
        code: str,
        message: str,
        *,
        node: str | None = None,
        line: int | None = None,
        column: int | None = None,
    ) -> None:
        if len(self.diagnostics) >= 64:
            self.truncated = True
            return
        self.truncated |= len(message) > 240
        self.diagnostics.append(
            Diagnostic(code=code, message=message[:240], node=node, line=line, column=column)
        )


class Failure(BaseModel):
    version: Literal[1] = 1
    ok: Literal[False] = False
    code: str
    message: str


class Rejected(Exception):
    """Only documented, public error messages may cross the transport boundary."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(code, message)
        self.error = Failure(code=code, message=message)
