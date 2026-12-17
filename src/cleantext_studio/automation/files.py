"""File capabilities and the single commit point for automation jobs."""

from __future__ import annotations

import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

from .contracts import MAX_FILE, MAX_TEXT, Rejected


@dataclass(frozen=True)
class Access:
    # Set only by the launcher. Tool arguments can never change this policy.
    root: Path | None = None
    cli: bool = False

    def resolve(self, value: str) -> Path:
        if not value or "\0" in value:
            raise Rejected("invalid_path", "Expected a document filename.")
        if self.cli:
            return Path(value)
        if self.root is None:
            raise Rejected("files_disabled", "File access requires starting cts-mcp with --root.")
        if (
            len(value) > 240
            or value.startswith(".")
            or value.endswith((" ", "."))
            or any(c in value for c in '/\\:*?"<>|')
            or any(ord(c) < 32 for c in value)
            or PureWindowsPath(value).is_reserved()
        ):
            raise Rejected("invalid_path", "Use a single non-hidden filename without directories.")
        return self.root / value

    def read(self, path: Path) -> bytes:
        info = path.stat(follow_symlinks=self.cli)
        if not stat.S_ISREG(info.st_mode) or (
            not self.cli
            and (
                info.st_nlink != 1
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            )
        ):
            raise Rejected("invalid_path", "Only regular document files are supported.")
        limit = MAX_FILE if self.cli or path.suffix.lower() == ".docx" else MAX_TEXT
        if info.st_size > limit:
            raise Rejected("size_limit", "Input exceeds the document byte limit.")
        flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
        if not self.cli:
            flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        with os.fdopen(os.open(path, flags), "rb") as stream:
            if not os.path.samestat(info, os.fstat(stream.fileno())):
                raise Rejected("invalid_path", "Input changed while opening.")
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise Rejected("size_limit", "Input exceeds the document byte limit.")
        return data


def publish(path: Path, data: bytes) -> None:
    """Create a sibling and commit without clobbering even on concurrent writes."""
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, prefix=".cts-") as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "nt":
            temporary.rename(path)  # Windows refuses replacement.
            temporary = None
        else:
            os.link(temporary, path)  # Atomic create-if-absent on local POSIX filesystems.
    except FileExistsError as exc:
        raise Rejected("conflict", "Output already exists. Choose a new filename.") from exc
    except OSError as exc:
        raise Rejected(
            "write_failed", "Cannot publish output. Check directory and storage."
        ) from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
