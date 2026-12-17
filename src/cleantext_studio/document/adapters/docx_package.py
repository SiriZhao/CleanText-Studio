"""Bound untrusted OPC packages before python-docx materializes the part graph."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from xml.parsers import expat
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile

MAX_PACKAGE_BYTES = 64 * 1024 * 1024
MAX_PARTS = 4096
MAX_EXPANDED_BYTES = 128 * 1024 * 1024
MAX_XML_BYTES = 32 * 1024 * 1024
MAX_XML_ELEMENTS = 750_000
MAX_GRID_CELLS = 250_000
MAX_COLUMNS = 1024


class UnsafeDocxError(ValueError):
    """A DOCX exceeds the resource budget or violates the OPC input contract."""


def check_grid(rows: int, columns: int) -> None:
    # A tiny w:gridSpan can request a huge rectangular allocation on re-export.
    if columns > MAX_COLUMNS or rows * columns > MAX_GRID_CELLS:
        raise UnsafeDocxError("docx_grid_limit")


def _deny_doctype(*args: object) -> None:
    raise UnsafeDocxError("docx_doctype")


def _check_parts(package: ZipFile) -> None:
    parts = package.infolist()
    if len(parts) > MAX_PARTS or sum(part.file_size for part in parts) > MAX_EXPANDED_BYTES:
        raise UnsafeDocxError("docx_expansion_limit")
    names: set[str] = set()
    remaining = MAX_XML_ELEMENTS

    def count_element(name: str, attributes: dict[str, str]) -> None:
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise UnsafeDocxError("docx_xml_node_limit")

    for part in parts:
        name = part.filename.casefold()
        if (
            name in names
            or part.orig_filename != part.filename
            or "\\" in name
            or ":" in name
            or any(piece in {"", "..", "."} for piece in name.removesuffix("/").split("/"))
        ):
            raise UnsafeDocxError("docx_part_name")
        names.add(name)
        if part.compress_type not in {ZIP_STORED, ZIP_DEFLATED} or part.flag_bits & 1:
            raise UnsafeDocxError("docx_unsupported_compression")
        if not name.endswith((".xml", ".rels")):
            continue
        if part.file_size > MAX_XML_BYTES:
            raise UnsafeDocxError("docx_xml_size_limit")
        # Parse the XML grammar, not a byte substring. This covers UTF-16 declarations,
        # ignores comments and stops before entity declarations can be evaluated.
        parser = expat.ParserCreate()
        parser.StartDoctypeDeclHandler = _deny_doctype
        parser.StartElementHandler = count_element
        with package.open(part) as stream:
            while chunk := stream.read(65536):
                parser.Parse(chunk, False)
            parser.Parse(b"", True)
    if not {"[content_types].xml", "_rels/.rels"} <= names:
        raise UnsafeDocxError("docx_missing_package_parts")


def checked_package(path: Path) -> BytesIO:
    """Parse exactly the bytes we checked, even if the original path is replaced."""
    with path.open("rb") as stream:
        snapshot = BytesIO(stream.read(MAX_PACKAGE_BYTES + 1))
    if snapshot.getbuffer().nbytes > MAX_PACKAGE_BYTES:
        raise UnsafeDocxError("docx_package_limit")
    try:
        with ZipFile(snapshot) as package:
            _check_parts(package)
    except (BadZipFile, expat.ExpatError, LookupError) as exc:
        raise UnsafeDocxError("docx_invalid_package") from exc
    snapshot.seek(0)
    return snapshot
