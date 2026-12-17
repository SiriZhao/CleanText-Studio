"""UTF-8 JSON interface. Every completed request produces one line."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import NoReturn

from pydantic import ValidationError

from cleantext_studio import __version__
from cleantext_studio.converters.engine import ConversionMode

from .contracts import MAX_FILE, Clean, Convert, Failure, Inspect, Options, Rejected, Report
from .files import Access
from .service import commit, process


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise Rejected("usage", "Invalid command. See cts --help or cts COMMAND --help.")


def _parse() -> tuple[list[Inspect], bool]:
    parser = Parser(prog="cts", description="Local CleanText Studio automation. Emits UTF-8 JSON.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="action", required=True)
    for name, model in (("clean", Clean), ("inspect", Inspect), ("convert", Convert)):
        command = commands.add_parser(name, help=model.__doc__)
        command.add_argument("input", help="A document path or - for UTF-8 stdin")
        command.add_argument(
            "--source", choices=["md", "txt"], help="Format for stdin (default md)"
        )
        if name in {"clean", "convert"}:
            command.add_argument("-o", "--output", help="New output file (never overwrites)")
        if name == "clean":
            command.add_argument("--options", default="{}", help="Desktop cleaning options as JSON")
        if name == "convert":
            command.add_argument("--target", choices=["txt", "md", "docx"], help="Or infer from -o")
            command.add_argument("--mode", choices=list(ConversionMode), default="faithful")
    batch = commands.add_parser(
        "batch", help="Convert files sequentially. Emit one JSON line each."
    )
    batch.add_argument("inputs", nargs="+", help="One or more document paths in processing order")
    batch.add_argument("-d", "--output-dir", required=True, type=Path)
    batch.add_argument("--target", choices=["txt", "md", "docx"], required=True)
    batch.add_argument("--mode", choices=list(ConversionMode), default="faithful")
    args = parser.parse_args()
    if args.action == "batch":
        args.output_dir.mkdir(parents=True, exist_ok=True)
        return [
            Convert(
                path=path,
                mode=args.mode,
                target=args.target,
                output=str(args.output_dir / f"{Path(path).stem}.{args.target}"),
            )
            for path in args.inputs
        ], True
    values = vars(args)
    name = values.pop("action")
    source = values.pop("input")
    if source == "-":
        data = sys.stdin.buffer.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            raise Rejected("size_limit", "stdin exceeds 20 MiB.")
        values["text"] = data.decode("utf-8-sig")
    else:
        values["path"] = source
    if name == "clean":
        values["options"] = Options.model_validate_json(args.options, strict=True)
        return [Clean(**values)], False
    if name == "convert":
        return [Convert(**values)], False
    return [Inspect(**values)], False


def _emit(result: Report | Failure, index: int = 0, total: int = 0) -> int:
    payload = result.model_dump(mode="json", exclude_none=True)
    if total:
        payload["batch"] = {"index": index, "total": total}
    line = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    sys.stdout.buffer.write(line.encode() + b"\n")
    sys.stdout.buffer.flush()
    if isinstance(result, Report):
        return 0
    if result.code == "cancelled":
        return 130
    if result.code in {"usage", "invalid_format", "invalid_target", "invalid_path"}:
        return 2
    if result.code in {"conflict", "io_error", "write_failed"}:
        return 3
    return 4


def main() -> int:
    access = Access(cli=True)
    status = 0
    index = total = 0
    try:
        requests, batch = _parse()
        total = len(requests) if batch else 0
        for index, request in enumerate(requests, 1):
            result: Report | Failure
            try:
                with tempfile.TemporaryDirectory(prefix="cts-job-") as directory:
                    report, data = process(request, access, Path(directory))
                result = commit(report, data, access)
            except Rejected as exc:
                result = exc.error
            status = max(status, _emit(result, index, total))
        return status
    except Rejected as exc:
        return _emit(exc.error)
    except (ValidationError, UnicodeError):
        return _emit(
            Failure(code="usage", message="Check options, UTF-8 encoding and input format.")
        )
    except KeyboardInterrupt:
        return _emit(Failure(code="cancelled", message="Cancelled."), index, total)
    except OSError:
        return _emit(
            Failure(code="io_error", message="Local storage or stream unavailable."), index, total
        )


if __name__ == "__main__":
    raise SystemExit(main())
