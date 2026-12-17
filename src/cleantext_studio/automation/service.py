"""One application boundary for the CLI and Agent tools, using the desktop engine."""

from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path

from cleantext_studio.converters.engine import (
    ConversionError,
    ConversionFormat,
    ConversionResult,
    DocumentConverter,
    LegacyDocUnavailableError,
    detect_format,
)
from cleantext_studio.document.adapters.docx import DocxSourceAdapter
from cleantext_studio.document.adapters.docx_package import UnsafeDocxError
from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.document.engine import SmartDocumentEngine
from cleantext_studio.models import ResidualWarning

from .contracts import (
    MAX_FILE,
    MAX_REPLY,
    MAX_TEXT,
    Artifact,
    Clean,
    Convert,
    Inspect,
    Rejected,
    Report,
)
from .files import Access, publish
from .inspection import describe


def _snapshot(request: Inspect, access: Access) -> tuple[bytes, ConversionFormat]:
    if request.text is not None:
        source = ConversionFormat(request.source or "md")
        data = request.text.encode("utf-8")
        if len(data) > (MAX_FILE if access.cli else MAX_TEXT):
            raise Rejected("size_limit", "Inline document exceeds the input byte limit.")
    else:
        assert request.path is not None
        path = access.resolve(request.path)
        legacy = path.suffix.lower() == ".doc"
        if legacy and not (access.cli and isinstance(request, Convert)):
            raise Rejected("invalid_format", "Use the local CLI converter for legacy DOC input.")
        if legacy:
            data = access.read(path)
            source = detect_format(path, data)
        else:
            source = detect_format(path)
            data = access.read(path)
    if source in {ConversionFormat.MARKDOWN, ConversionFormat.TEXT} and b"\0" in data:
        raise Rejected("invalid_text", "Expected UTF-8 text without NUL characters.")
    return data, source


def _target(request: Clean | Convert, access: Access) -> ConversionFormat:
    selected = request.target if isinstance(request, Convert) else "txt"
    if request.output is not None:
        path = access.resolve(request.output)
        # Never inspect existing output data, including legacy .doc targets.
        fmt = detect_format(path, b"")
        if selected and selected != fmt:
            raise Rejected("invalid_target", "Output extension must match the target format.")
        if path.exists(follow_symlinks=False):
            raise Rejected("conflict", "Output already exists. Choose a new filename.")
        return fmt
    if selected not in {"txt", "md"}:
        raise Rejected("invalid_target", "Specify output or an inline txt/md target.")
    return ConversionFormat(selected)


def _result(
    request: Clean | Convert, access: Access, report: Report, data: bytes
) -> tuple[Report, bytes]:
    if len(data) > MAX_FILE:
        raise Rejected("size_limit", "Output exceeds the file byte limit.")
    if request.output is None:
        if not access.cli and len(data) > MAX_REPLY:
            raise Rejected("size_limit", "Inline result is too large. Use a file output.")
        report.text = data.decode("utf-8-sig")
        return report, b""
    report.artifact = Artifact(
        path=request.output, bytes=len(data), sha256=hashlib.sha256(data).hexdigest()
    )
    return report, data


def _diagnose(report: Report, items: list[ResidualWarning], warnings: list[str]) -> None:
    # Conversion also supplies legacy string messages. Do not double-count their typed forms.
    represented: set[str] = set()
    for item in items:
        represented.add(f"{item.kind}:{item.line}:{item.column}")
        represented.add(f"{item.block_id}: {item.kind}")
        report.warn(
            item.kind,
            item.suggestion,
            line=item.line,
            column=item.column,
            node=item.block_id or None,
        )
    for warning in warnings:
        if warning not in represented:
            report.warn("conversion", warning)


def _describe_conversion(report: Report, converted: ConversionResult) -> None:
    _diagnose(report, converted.residuals, converted.warnings)
    if converted.tree is not None:
        describe(converted.tree, report)


def _process(request: Inspect, access: Access, directory: Path) -> tuple[Report, bytes]:
    target = _target(request, access) if isinstance(request, (Clean, Convert)) else None
    data, source = _snapshot(request, access)
    path = directory / f"input.{source.value}"
    if isinstance(request, Convert):
        assert target is not None
        if source == target:
            raise Rejected("invalid_target", "Choose a different format for conversion.")
        converter = DocumentConverter()
        if target == ConversionFormat.DOCX or source in {
            ConversionFormat.DOCX,
            ConversionFormat.DOC,
        }:
            path.write_bytes(data)
            out = directory / f"output.{target.value}"
            converted = converter.convert_file(path, out, request.mode)
            if out.stat().st_size > MAX_FILE:
                raise Rejected("size_limit", "Output exceeds the file byte limit.")
            output = out.read_bytes()
        else:
            converted = converter.convert_text(
                data.decode("utf-8-sig"), source, target, request.mode
            )
            output = (converted.content or "").encode("utf-8")
        report = Report(operation="convert", source=source, target=target)
        _describe_conversion(report, converted)
        return _result(request, access, report, output)

    document: DocumentTree | str
    if source == ConversionFormat.DOCX:
        path.write_bytes(data)
        document = DocxSourceAdapter().read_tree(path)
    else:
        document = data.decode("utf-8-sig")
    if isinstance(request, Clean):
        report = Report(operation="clean", source=source, target="txt")
        cleaned = SmartDocumentEngine().process(document, request.options)
        report.changes = dict(Counter(record.rule_id for record in cleaned.change_records))
        _diagnose(report, cleaned.residuals, [])
        if isinstance(cleaned.document_tree, DocumentTree):
            describe(cleaned.document_tree, report)
        return _result(request, access, report, cleaned.text.encode("utf-8"))

    report = Report(operation="inspect", source=source)
    if isinstance(document, str):
        # Project exactly the tree used by Markdown/TXT -> Word, without writing a Word file.
        projection = DocumentConverter().convert_text(document, source, ConversionFormat.DOCX)
        if projection.tree is None:
            raise Rejected("missing_tree", "The document could not be represented as a tree.")
        _describe_conversion(report, projection)
    else:
        describe(document, report)
    return report, b""


def process(request: Inspect, access: Access, directory: Path) -> tuple[Report, bytes]:
    """Workers may write only into their parent-owned scratch directory."""
    try:
        return _process(request, access, directory)
    except Rejected:
        raise
    except LegacyDocUnavailableError as exc:
        raise Rejected(
            "legacy_unavailable", "Legacy DOC requires a local LibreOffice install."
        ) from exc
    except ConversionError as exc:
        raise Rejected("invalid_format", "Check document format and supported extensions.") from exc
    except UnsafeDocxError as exc:
        raise Rejected("invalid_docx", "DOCX failed package, XML or grid validation.") from exc
    except UnicodeError as exc:
        raise Rejected("invalid_text", "Expected a UTF-8 document.") from exc
    except OSError as exc:
        raise Rejected(
            "io_error", "Document is missing, inaccessible or storage is unavailable."
        ) from exc
    except Exception as exc:
        # Third-party parsing exceptions may contain document contents and absolute paths.
        raise Rejected("processing_failed", "Unable to process this document.") from exc


def commit(report: Report, data: bytes, access: Access) -> Report:
    if report.artifact:
        publish(access.resolve(report.artifact.path), data)
    return report
