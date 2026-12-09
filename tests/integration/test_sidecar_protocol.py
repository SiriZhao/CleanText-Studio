from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from docx import Document

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = ROOT / "web" / "src-tauri" / "python" / "bridge.py"
FIXTURES = ROOT / "tests" / "fixtures"
PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"


def run_engine(*requests: dict[str, object], deep_json: bool = False) -> list[dict[str, object]]:
    frames = [json.dumps(request, ensure_ascii=False) for request in requests]
    if deep_json:
        frames.append("[" * 50_000 + "0" + "]" * 50_000)
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "src")
    result = subprocess.run(
        [str(PYTHON), str(BRIDGE)],
        input=("\n".join(frames) + "\n").encode("utf-8"),
        text=False,
        capture_output=True,
        cwd=ROOT,
        env=environment,
        timeout=90,
        check=False,
    )
    stderr = result.stderr.decode("utf-8", errors="replace")
    assert result.returncode == 0, stderr
    stdout = result.stdout.decode("utf-8")
    return [json.loads(line) for line in stdout.splitlines()]


def completed(frames: list[dict[str, object]], request_id: str) -> dict[str, object]:
    return next(frame for frame in frames if frame.get("requestId") == request_id and "ok" in frame)


def test_versioned_protocol_cleans_and_converts_with_progress() -> None:
    frames = run_engine(
        {"protocolVersion": 1, "requestId": "health", "operation": "health", "payload": {}},
        {
            "protocolVersion": 1,
            "requestId": "clean",
            "operation": "clean",
            "payload": {"text": "# Title\n\nText 😀", "options": {"removeEmoji": True}},
        },
        {
            "protocolVersion": 1,
            "requestId": "convert",
            "operation": "convert",
            "payload": {"text": "1. Deploy", "sourceFormat": "txt", "targetFormat": "md", "mode": "smart"},
        },
    )
    assert completed(frames, "health")["result"]["protocolVersion"] == 1
    assert "started" in {frame.get("phase") for frame in frames if frame.get("requestId") == "clean"}
    assert "Title" in completed(frames, "clean")["result"]["text"]
    assert "Deploy" in completed(frames, "convert")["result"]["text"]


def test_protocol_reports_typed_errors_and_recovers_from_deep_json() -> None:
    frames = run_engine(
        {"protocolVersion": 9, "requestId": "version", "operation": "health", "payload": {}},
        {"protocolVersion": 1, "requestId": "unsupported", "operation": "unknown", "payload": {}},
        {"protocolVersion": 1, "requestId": "format", "operation": "convert", "payload": {
            "text": "x", "sourceFormat": "exe", "targetFormat": "md",
        }},
        deep_json=True,
    )
    assert completed(frames, "version")["error"]["code"] == "unsupported_protocol"
    assert completed(frames, "unsupported")["error"]["code"] == "unsupported_operation"
    assert completed(frames, "format")["error"]["code"] == "conversion_failed"
    assert completed(frames, None)["error"]["code"] == "invalid_request"


def test_file_import_and_atomic_text_export(tmp_path: Path) -> None:
    source = FIXTURES / "v1.6.0" / "opinion-dynamics-source.txt"
    output = tmp_path / "export.txt"
    frames = run_engine(
        {"protocolVersion": 1, "requestId": "import", "operation": "import", "payload": {"path": str(source)}},
        {"protocolVersion": 1, "requestId": "export", "operation": "export", "payload": {
            "path": str(output), "format": "txt", "text": "CleanText local export\n",
        }},
    )
    imported = completed(frames, "import")["result"]
    assert imported["name"] == source.name
    assert imported["text"]
    assert output.read_text(encoding="utf-8") == "CleanText local export\n"
    assert completed(frames, "export")["result"]["bytes"] == output.stat().st_size


def test_docx_import_and_export_preserve_structured_document(tmp_path: Path) -> None:
    source = tmp_path / "import-source.docx"
    document = Document()
    document.add_heading("Import checks", level=1)
    document.add_paragraph("Structured content survives a local import.")
    document.save(source)
    output = tmp_path / "roundtrip.docx"
    frames = run_engine(
        {"protocolVersion": 1, "requestId": "docx-import", "operation": "import", "payload": {"path": str(source)}},
        {"protocolVersion": 1, "requestId": "docx-export", "operation": "export", "payload": {
            "path": str(output), "format": "docx", "text": "# Export\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n",
        }},
    )
    imported_text = completed(frames, "docx-import")["result"]["text"]
    assert "Import checks" in imported_text
    assert "Structured content survives" in imported_text
    assert output.is_file()
    assert output.stat().st_size > 0
    assert completed(frames, "docx-export")["result"]["bytes"] == output.stat().st_size


@pytest.mark.skipif(sys.platform != "win32", reason="The native single-file PyInstaller build is verified on Windows.")
def test_bundled_sidecar_handles_health_and_clean() -> None:
    executable = ROOT / "web" / "src-tauri" / "binaries" / "cleantext-engine-x86_64-pc-windows-msvc.exe"
    if not executable.exists():
        pytest.skip("Build the Windows sidecar before running its smoke test.")
    result = subprocess.run(
        [str(executable)],
        input=(
            b'{"protocolVersion":1,"requestId":"health","operation":"health","payload":{}}\n'
            b'{"protocolVersion":1,"requestId":"clean","operation":"clean","payload":{"text":"# Local"}}\n'
        ),
        capture_output=True,
        text=False,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    responses = [json.loads(line) for line in result.stdout.decode("utf-8").splitlines() if '"ok"' in line]
    assert [item["requestId"] for item in responses] == ["health", "clean"]
