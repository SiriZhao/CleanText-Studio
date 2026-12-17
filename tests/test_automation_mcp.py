"""Real current and legacy MCP handshakes over stdio with the installed executable."""

from __future__ import annotations

import asyncio
import json
import os
import sysconfig
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest

from cleantext_studio.automation.contracts import Report
from cleantext_studio.cleaners import clean_text

mcp = pytest.importorskip("mcp", reason="Install the [mcp] extra for the stdio integration tests.")
SAMPLE = Path(__file__).resolve().parents[1] / "evaluation/showcase/field-notes.md"


def client(root: Path | None, mode: str = "auto") -> mcp.Client:
    command = Path(sysconfig.get_path("scripts")) / (
        "cts-mcp.exe" if os.name == "nt" else "cts-mcp"
    )
    assert command.exists(), "Install the project with the [mcp] extra."
    return mcp.Client(
        mcp.StdioServerParameters(command=str(command), args=["--root", str(root)] if root else []),
        mode=mode,
        read_timeout_seconds=35,
    )


def test_modern_mcp_file_pipeline(tmp_path: Path) -> None:
    async def run() -> None:
        raw = SAMPLE.read_text(encoding="utf-8")
        (tmp_path / "sample.md").write_text(raw, encoding="utf-8")
        async with client(tmp_path) as session:
            assert session.protocol_version == "2026-07-28"
            assert session.server_info.name == "cleantext-studio"
            assert session.session.discover_result.capabilities.tools is not None
            tools = {tool.name: tool for tool in (await session.list_tools()).tools}
            assert set(tools) == {"clean_document", "inspect_document", "convert_document"}
            assert tools["inspect_document"].annotations.read_only_hint
            assert not tools["convert_document"].annotations.destructive_hint
            assert tools["convert_document"].input_schema["additionalProperties"] is False
            assert "tables" in tools["inspect_document"].output_schema["properties"]
            clean = await session.call_tool("clean_document", {"text": raw})
            assert not clean.is_error and clean.structured_content["text"] == clean_text(raw).text
            assert json.loads(clean.content[0].text) == clean.structured_content
            report = Report.model_validate(clean.structured_content)
            assert report.counts["table"] == 1
            bad = await session.call_tool(
                "clean_document", {"text": "secret", "options": {"extra": True}}
            )
            assert bad.is_error and bad.structured_content["code"] == "invalid_argument"
            assert "secret" not in bad.content[0].text
            for payload, expected in (
                ({"path": "../sample.md"}, "invalid_path"),
                ({"path": "sample.md", "text": "other"}, "invalid_argument"),
                ({"path": "missing.md"}, "io_error"),
            ):
                rejected = await session.call_tool("inspect_document", payload)
                assert rejected.is_error and rejected.structured_content["code"] == expected
            args = {"path": "sample.md", "output": "结果.docx"}
            converted = await session.call_tool("convert_document", args)
            assert not converted.is_error, converted
            output = tmp_path / converted.structured_content["artifact"]["path"]
            with ZipFile(output) as docx:
                tree = ET.fromstring(docx.read("word/document.xml"))
            assert len(tree.findall(".//{*}oMath")) == 3
            assert tree.find(".//{*}tbl//{*}tc//{*}oMath//{*}f//{*}rad") is not None
            checked = await session.call_tool("inspect_document", {"path": output.name})
            assert not checked.is_error
            assert len(checked.structured_content["formulas"]) == 3
            assert checked.structured_content["tables"][0]["columns"] == 3
            conflict = await session.call_tool("convert_document", args)
            assert conflict.is_error and conflict.structured_content["code"] == "conflict"

    asyncio.run(run())


def test_legacy_handshake_and_default_inline_policy() -> None:
    async def run() -> None:
        async with client(None, mode="legacy") as session:
            assert session.protocol_version == "2025-11-25"
            assert session.server_capabilities.tools is not None
            assert len((await session.list_tools()).tools) == 3
            result = await session.call_tool(
                "convert_document", {"text": "**Local**", "target": "txt"}
            )
            assert not result.is_error and result.structured_content["text"] == "Local"
            for name, args in (
                ("inspect_document", {"path": "note.md"}),
                ("convert_document", {"text": "inline", "output": "note.docx"}),
            ):
                denied = await session.call_tool(name, args)
                assert denied.is_error and denied.structured_content["code"] == "files_disabled"

    asyncio.run(run())


def test_cancelled_job_never_publishes_and_next_call_succeeds(tmp_path: Path) -> None:
    async def run() -> None:
        started = asyncio.Event()

        async def progress(value: float, total: float | None, message: str | None) -> None:
            if value == 0:
                started.set()

        async with client(tmp_path) as session:
            job = asyncio.create_task(
                session.call_tool(
                    "convert_document",
                    {"text": "Parameters $x^2$.\n\n" * 1500, "output": "cancelled.docx"},
                    progress_callback=progress,
                )
            )
            await asyncio.wait_for(started.wait(), timeout=10)
            job.cancel()
            with pytest.raises(asyncio.CancelledError):
                await job
            after = await session.call_tool("inspect_document", {"text": "$x^2$"})
            assert not after.is_error and len(after.structured_content["formulas"]) == 1
        assert not list(tmp_path.iterdir())

    asyncio.run(run())
