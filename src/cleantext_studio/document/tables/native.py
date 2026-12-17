"""Thin ABI adapter. Resolve only our packaged library, never the cwd or PATH."""

import ctypes
import json
import sys
from functools import cache
from pathlib import Path
from typing import Any, TypedDict


class ScannedTable(TypedDict):
    start: int
    end: int
    kind: str
    recovered: bool
    rows: list[list[str]]


@cache
def library() -> ctypes.CDLL:
    name = {"win32": "cts_structure.dll", "darwin": "libcts_structure.dylib"}.get(
        sys.platform, "libcts_structure.so"
    )
    path = Path(__file__).resolve().parents[2] / "_native" / name
    if not path.is_file():
        raise RuntimeError("Missing CTS core. Reinstall or run python scripts/build_structure.py.")
    api = ctypes.CDLL(str(path))
    if api.cts_abi() != 1:
        raise RuntimeError("Unsupported CTS structure ABI")
    api.cts_scan.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
    api.cts_scan.restype = ctypes.c_void_p
    api.cts_row.argtypes = api.cts_scan.argtypes
    api.cts_row.restype = ctypes.c_void_p
    api.cts_free.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    api.cts_free.restype = None
    return api


def _decode(text: str, row: bool) -> Any:
    api = library()
    data = text.encode("utf-8")
    ptr = (api.cts_row if row else api.cts_scan)(data, len(data))
    if not ptr:
        raise ValueError("Table scan exceeded document size, candidate count or grid limits.")
    size = int.from_bytes(ctypes.string_at(ptr, 4), "little")
    try:
        return json.loads(ctypes.string_at(ptr + 4, size))
    finally:
        api.cts_free(ptr, size + 4)


def scan_tables(text: str) -> list[ScannedTable]:
    result: list[ScannedTable] = _decode(text, False)
    return result


def split_pipe_row(text: str) -> list[str]:
    result: list[str] = _decode(text, True)
    return result
