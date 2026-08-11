from __future__ import annotations

from pathlib import Path

import pytest

from cleantext_studio.importers import (
    EncodingDetectionError,
    FileTooLargeError,
    UnsupportedFileTypeError,
    import_file,
    import_source,
)


def test_import_source_reads_text_and_reports_encoding(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("hello\nworld", encoding="utf-8")
    source = import_source(path)
    assert source.source_format == "plain_text"
    assert source.encoding.upper() in {"ASCII", "UTF-8", "UTF-16"}
    assert source.text.replace("\r\n", "\n") == "hello\nworld"
    assert import_file(path).replace("\r\n", "\n") == "hello\nworld"


def test_import_source_reads_markdown(tmp_path: Path) -> None:
    path = tmp_path / "notes.md"
    path.write_bytes("\ufeff# Title\n".encode("utf-8"))
    source = import_source(path)
    assert source.source_format == "markdown"
    assert source.text.startswith("# Title")


def test_import_errors_are_translatable_codes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    unsupported = tmp_path / "notes.xyz"
    unsupported.write_text("x", encoding="utf-8")
    with pytest.raises(UnsupportedFileTypeError) as exc:
        import_source(unsupported)
    assert exc.value.code == "unsupported_file_type"

    too_large = tmp_path / "large.txt"
    too_large.write_bytes(b"x" * (3 * 1024 * 1024))
    with pytest.raises(FileTooLargeError) as exc:
        import_source(too_large, max_mb=2)
    assert exc.value.code == "file_too_large"

    unknown = tmp_path / "unknown.txt"
    unknown.write_bytes(b"")
    class NoMatch:
        @staticmethod
        def best() -> None:
            return None

    monkeypatch.setattr(
        "cleantext_studio.importers.files.from_bytes",
        lambda _data: NoMatch(),
    )
    try:
        import_source(unknown)
    except EncodingDetectionError as exc:
        assert exc.code == "encoding_detection_failed"
    else:
        pytest.fail("expected encoding detection failure")
