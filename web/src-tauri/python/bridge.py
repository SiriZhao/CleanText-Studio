"""Versioned JSON Lines engine for the CleanText Studio desktop shell."""

from __future__ import annotations

import json
import logging
import sys
import threading
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from cleantext_studio import __version__
from cleantext_studio.cleaners import clean_text
from cleantext_studio.converters.engine import ConversionFormat, ConversionMode, DocumentConverter
from cleantext_studio.document.tables.native import library
from cleantext_studio.exporters.files import DocxRenderer, atomic_output
from cleantext_studio.importers.files import import_file
from cleantext_studio.models import CleanOptions, ResidualWarning

PROTOCOL_VERSION = 1
MAX_FRAME_BYTES = 20 * 1024 * 1024
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_WORKERS = 4
logging.basicConfig(stream=sys.stderr, level=logging.WARNING)


class CancelledOperation(Exception):
    """Raised when a request is cancelled before its result is emitted."""


class RequestContext:
    def __init__(self, request_id: str | None) -> None:
        self.request_id = request_id
        self.cancelled = threading.Event()

    def check_cancelled(self) -> None:
        if self.cancelled.is_set():
            raise CancelledOperation()


def response(request_id: Any, *, result: Any = None, error: dict[str, str] | None = None) -> dict[str, Any]:
    return {
        "protocolVersion": PROTOCOL_VERSION,
        "requestId": request_id,
        "ok": error is None,
        "result": result,
        "error": error,
    }


def progress(request_id: str | None, phase: str, percent: int) -> dict[str, Any]:
    return {
        "protocolVersion": PROTOCOL_VERSION,
        "event": "progress",
        "requestId": request_id,
        "phase": phase,
        "percent": max(0, min(100, percent)),
    }


def _clean_options(payload: Mapping[str, Any]) -> CleanOptions:
    aliases = {
        "removeMarkdown": "remove_markdown",
        "removeEmoji": "remove_emoji",
        "cleanInstructionalLabels": "clean_instructional_labels",
        "preserveMath": "protect_math",
    }
    if not isinstance(payload, Mapping):
        raise ValueError("Cleaning options must be an object.")
    values = {aliases.get(str(key), str(key)): value for key, value in payload.items()}
    return CleanOptions(**{key: value for key, value in values.items() if key in CleanOptions.model_fields})


def _format(value: Any) -> ConversionFormat:
    try:
        return ConversionFormat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("Unsupported source or target format.") from error


def _diagnostics(residuals: list[ResidualWarning]) -> list[dict[str, Any]]:
    return [
        {
            "code": item.kind, "severity": item.severity,
            "line": item.line, "column": item.column, "blockId": item.block_id,
        }
        for item in residuals
    ]


def _import_document(path: Path, context: RequestContext) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError("The selected document is no longer available.")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError("The selected file exceeds the 20 MiB limit.")
    suffix = path.suffix.casefold()
    context.check_cancelled()
    if suffix in {".docx", ".doc"}:
        converted = DocumentConverter().read_markdown(path)
        context.check_cancelled()
        return {
            "name": path.name,
            "format": suffix.lstrip("."),
            "text": converted.content,
            "warnings": converted.warnings,
            "diagnostics": _diagnostics(converted.residuals),
        }
    if suffix not in {".txt", ".md", ".markdown"}:
        raise ValueError("Choose a Markdown, TXT, DOCX, or DOC document.")
    text = import_file(path)
    return {
        "name": path.name,
        "format": "md" if suffix in {".md", ".markdown"} else "txt",
        "text": text,
        "warnings": [],
    }


def _export_document(payload: Mapping[str, Any], context: RequestContext) -> dict[str, Any]:
    text = payload.get("text")
    raw_path = payload.get("path")
    target_format = _format(payload.get("format"))
    if not isinstance(text, str) or not isinstance(raw_path, str) or not raw_path:
        raise ValueError("Text, destination path, and target format are required.")
    if len(text.encode("utf-8")) > MAX_FILE_BYTES:
        raise ValueError("Text exceeds the 20 MiB limit.")
    path = Path(raw_path)
    expected_suffix = {ConversionFormat.MARKDOWN: ".md", ConversionFormat.TEXT: ".txt", ConversionFormat.DOCX: ".docx"}.get(target_format)
    if expected_suffix is None or path.suffix.casefold() != expected_suffix:
        raise ValueError("The selected destination does not match the requested export format.")
    context.check_cancelled()
    result: dict[str, Any] = {"path": str(path), "format": target_format.value}
    with atomic_output(path) as temporary_path:
        if target_format == ConversionFormat.DOCX:
            converted = DocumentConverter().convert_text(
                text, ConversionFormat.MARKDOWN, ConversionFormat.DOCX,
            )
            if converted.tree is None:
                raise ValueError("Unable to construct a document tree for DOCX export")
            context.check_cancelled()
            renderer = DocxRenderer()
            renderer.render_tree(converted.tree).save(temporary_path)
            result["diagnostics"] = _diagnostics(converted.residuals)
            result["warnings"] = converted.warnings
            result["statistics"] = {
                **converted.stats, "nativeFormulas": renderer.formulas_as_omml,
                "fallbackFormulas": renderer.formulas_as_text,
            }
        else:
            if target_format == ConversionFormat.TEXT:
                text = text.replace("\r\n", "\n").replace("\r", "\n")
            temporary_path.write_text(text, encoding="utf-8", newline="\n")
        context.check_cancelled()
    return {**result, "bytes": path.stat().st_size}


def handle_request(request: Any, context: RequestContext) -> dict[str, Any]:
    if not isinstance(request, Mapping):
        return response(None, error={"code": "invalid_request", "message": "Request must be a JSON object."})
    request_id = request.get("requestId")
    if not isinstance(request_id, str) or not request_id:
        return response(request_id, error={"code": "invalid_request", "message": "requestId must be a non-empty string."})
    if request.get("protocolVersion") != PROTOCOL_VERSION:
        return response(request_id, error={"code": "unsupported_protocol", "message": "Unsupported protocol version."})
    operation = request.get("operation")
    payload = request.get("payload", {})
    if not isinstance(payload, Mapping):
        return response(request_id, error={"code": "invalid_request", "message": "Payload must be a JSON object."})
    context.check_cancelled()
    if operation == "health":
        return response(request_id, result={"engineVersion": __version__, "protocolVersion": PROTOCOL_VERSION, "structureAbi": library().cts_abi()})
    if operation == "legacyPreferences":
        from legacy_preferences import legacy_preferences, profile_override

        config = profile_override("CLEANTEXT_CONFIG_HOME")
        return response(request_id, result={} if config else legacy_preferences())
    if operation == "import":
        path = payload.get("path")
        if not isinstance(path, str) or not path:
            return response(request_id, error={"code": "invalid_request", "message": "A selected file path is required."})
        try:
            return response(request_id, result=_import_document(Path(path), context))
        except FileNotFoundError as error:
            return response(request_id, error={"code": "file_not_found", "message": str(error)})
        except ValueError as error:
            return response(request_id, error={"code": "invalid_format", "message": str(error)})
    if operation == "export":
        try:
            return response(request_id, result=_export_document(payload, context))
        except ValueError as error:
            return response(request_id, error={"code": "invalid_request", "message": str(error)})
        except OSError:
            return response(request_id, error={"code": "file_write_failed", "message": "The document could not be written."})
    text = payload.get("text")
    if operation in {"clean", "convert"} and not isinstance(text, str):
        return response(request_id, error={"code": "invalid_request", "message": "Text must be a string."})
    if operation not in {"clean", "convert"}:
        return response(request_id, error={"code": "unsupported_operation", "message": f"Unsupported operation: {operation}."})
    if len(text.encode("utf-8")) > MAX_FRAME_BYTES:
        return response(request_id, error={"code": "resource_limit", "message": "Text exceeds the 20 MiB limit."})
    if operation == "clean":
        try:
            options = _clean_options(payload.get("options", {}))
        except (TypeError, ValueError) as error:
            return response(request_id, error={"code": "invalid_request", "message": str(error)})
        result = clean_text(text, options)
        context.check_cancelled()
        return response(
            request_id,
            result={
                "text": result.text,
                "warnings": [f"{w.kind}:{w.line}:{w.column}" for w in result.residuals],
                "diagnostics": _diagnostics(result.residuals),
                "statistics": {
                    "sourceCharacters": len(text),
                    "resultCharacters": len(result.text),
                    "blocks": len(result.blocks),
                    "tables": result.stats.tables_detected,
                    "formulas": result.stats.formulas_detected,
                    "elapsedMs": round(result.stats.elapsed_ms, 2),
                },
            },
        )
    try:
        source_format = _format(payload.get("sourceFormat"))
        target_format = _format(payload.get("targetFormat"))
        mode = ConversionMode(payload.get("mode", "faithful"))
        converted = DocumentConverter().convert_text(text, source_format, target_format, mode)
    except ValueError as error:
        return response(request_id, error={"code": "conversion_failed", "message": str(error)})
    context.check_cancelled()
    return response(
        request_id,
        result={
            "format": target_format.value,
            "text": converted.content if converted.content is not None else text,
            "warnings": converted.warnings,
            "diagnostics": _diagnostics(converted.residuals),
            "statistics": converted.stats,
        },
    )


def emit(frame: dict[str, Any], lock: threading.Lock) -> None:
    payload = json.dumps(frame, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
    with lock:
        sys.stdout.buffer.write(payload)
        sys.stdout.buffer.flush()


def main() -> int:
    contexts: dict[str, RequestContext] = {}
    contexts_lock = threading.Lock()
    output_lock = threading.Lock()
    service = None
    if "--intelligence" in sys.argv:
        from intelligence_api import IntelligenceService

        service = IntelligenceService()

    def run(request: Any, context: RequestContext) -> None:
        request_id = request.get("requestId") if isinstance(request, Mapping) else None
        try:
            emit(progress(context.request_id, "started", 5), output_lock)
            if service is not None:
                from intelligence_api import intelligence_error

                try:
                    operation = request.get("operation") if isinstance(request, Mapping) else None
                    payload = request.get("payload") if isinstance(request, Mapping) else None
                    if not isinstance(operation, str) or not isinstance(payload, Mapping):
                        raise ValueError("invalid request")
                    if request.get("protocolVersion") != PROTOCOL_VERSION or not context.request_id:
                        raise ValueError("invalid protocol frame")

                    def send(event: dict[str, Any]) -> None:
                        emit({**event, "protocolVersion": PROTOCOL_VERSION, "requestId": context.request_id}, output_lock)

                    value = service.handle(operation, payload, context.cancelled, send)
                    context.check_cancelled()
                    result = response(context.request_id, result=value)
                except Exception as exc:
                    code = intelligence_error(exc, context.cancelled)
                    result = response(context.request_id, error={"code": code, "message": code})
            else:
                result = handle_request(request, context)
            emit(progress(context.request_id, "completed", 100), output_lock)
            emit(result, output_lock)
        except CancelledOperation:
            emit(response(context.request_id, error={"code": "cancelled", "message": "The operation was cancelled."}), output_lock)
        except Exception:
            logging.error("engine_failure: document request failed")
            emit(response(context.request_id, error={"code": "engine_failure", "message": "The local engine could not process this request."}), output_lock)
        finally:
            if isinstance(request_id, str):
                with contexts_lock:
                    if contexts.get(request_id) is context:
                        contexts.pop(request_id, None)

    with ThreadPoolExecutor(max_workers=1 if service else MAX_WORKERS, thread_name_prefix="cleantext-engine") as executor:
        while frame := sys.stdin.buffer.readline(MAX_FRAME_BYTES + 1):
            if len(frame) > MAX_FRAME_BYTES:
                while not frame.endswith(b"\n"):
                    frame = sys.stdin.buffer.readline(MAX_FRAME_BYTES + 1)
                    if not frame:
                        break
                emit(response(None, error={"code": "resource_limit", "message": "Request exceeds the 20 MiB limit."}), output_lock)
                continue
            try:
                request: Any = json.loads(frame)
            except (UnicodeDecodeError, json.JSONDecodeError, RecursionError):
                emit(response(None, error={"code": "invalid_request", "message": "Request is not valid UTF-8 JSON."}), output_lock)
                continue
            if isinstance(request, Mapping) and request.get("operation") == "cancel":
                target_id = request.get("payload", {}).get("requestId") if isinstance(request.get("payload"), Mapping) else None
                with contexts_lock:
                    target = contexts.get(target_id) if isinstance(target_id, str) else None
                if target is None:
                    emit(response(request.get("requestId"), result={"cancelled": False}), output_lock)
                else:
                    target.cancelled.set()
                    emit(response(request.get("requestId"), result={"cancelled": True, "requestId": target_id}), output_lock)
                continue
            request_id = request.get("requestId") if isinstance(request, Mapping) else None
            if not isinstance(request_id, str) or not request_id or len(request_id) > 256:
                emit(response(None, error={"code": "invalid_request", "message": "Invalid requestId."}), output_lock)
                continue
            context = RequestContext(request_id)
            if isinstance(request_id, str):
                with contexts_lock:
                    if len(contexts) >= MAX_WORKERS * 2:
                        emit(response(request_id, error={"code": "busy", "message": "Engine queue full."}), output_lock)
                        continue
                    if request_id in contexts:
                        emit(response(request_id, error={"code": "duplicate_request", "message": "requestId is already active."}), output_lock)
                        continue
                    contexts[request_id] = context
            executor.submit(run, request, context)
    if service is not None:
        service.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
