"""Exercise the installed CLI and official MCP client against the shared public fixture."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sysconfig
from importlib.metadata import version
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document
from mcp import Client, StdioServerParameters

SOURCE = Path(__file__).resolve().parents[1] / "evaluation/showcase/field-notes.md"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def executable(name: str) -> str:
    path = Path(sysconfig.get_path("scripts")) / (name + ".exe" if os.name == "nt" else name)
    require(path.is_file(), "Install the project with its [mcp] extra first.")
    return str(path)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cli(directory: Path, *args: str) -> dict[str, Any]:
    job = subprocess.run(
        [executable("cts"), *args], cwd=directory, capture_output=True, timeout=60, check=False
    )
    if job.returncode:
        raise RuntimeError(job.stdout.decode() or job.stderr.decode(errors="replace"))
    return dict(json.loads(job.stdout))


def inspect_word(path: Path) -> dict[str, Any]:
    """Read the actual XML independently of CTS, including the two formula locations."""
    with ZipFile(path) as archive:
        require(archive.testzip() is None, f"{path.name}: invalid CRC")
        body = ET.fromstring(archive.read("word/document.xml"))
    tables = body.findall(".//w:tbl", NS)
    formulas = body.findall(".//m:oMath", NS)
    require(len(tables) == 1 and len(formulas) == 3, f"{path.name}: table or OMML count changed")
    rows = [row.findall("w:tc", NS) for row in tables[0].findall("w:tr", NS)]
    widths = [len(row) for row in rows]
    require(widths == [3, 3, 3], f"{path.name}: wrong table grid")
    require(rows[1][1].find(".//m:oMath/m:f/m:den/m:rad", NS) is not None, "Missing nested radical")
    require(rows[2][1].find(".//m:oMath/m:sSubSup", NS) is not None, "Missing paired scripts")
    require(body.find(".//m:oMath/m:nary", NS) is not None, "Missing sum")
    doc = Document(str(path))
    readout = [doc.tables[0].cell(i, 2).text for i in (1, 2)]
    require(readout == ["a|b", "0.025 mg"], "Cell content was changed")
    code = doc.tables[0].cell(1, 2).paragraphs[0].runs
    require(
        any(run.style.name == "InlineCode" and run.text == "a|b" for run in code),
        "Table code was not emitted with a character style",
    )
    links = [link.url for paragraph in doc.paragraphs for link in paragraph.hyperlinks]
    if path.name != "cleaned.docx":
        require("https://example.org/run?trial=7" in links, "Missing native hyperlink")
    text = "\n".join(p.text for p in doc.paragraphs)
    require(all(value in text for value in ("東京", "القاهرة", "$not_math$")), "Lost prose or code")
    return {
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
        "tables": len(tables),
        "row_widths": widths,
        "omml": len(formulas),
        "readout": readout,
        "native_links": links,
        "verified_elements": ["m:f/m:den/m:rad", "m:sSubSup", "m:nary"],
    }


async def run(directory: Path) -> dict[str, Any]:
    directory.mkdir(exist_ok=True, parents=True)
    require(
        not any(directory.iterdir()), "Use an empty output directory. No files are overwritten."
    )
    source = shutil.copyfile(SOURCE, directory / SOURCE.name)
    inspected = cli(directory, "inspect", source.name)
    cleaned = cli(directory, "clean", source.name, "-o", "cleaned.txt")
    direct = cli(directory, "convert", source.name, "-o", "direct.docx")
    after = cli(directory, "convert", "cleaned.txt", "-o", "cleaned.docx")
    require(cleaned["changes"].get("table:inferred_divider") == 1, "Table repair not recorded")
    require(
        sha256(directory / "cleaned.txt") == cleaned["artifact"]["sha256"], "Clean hash mismatch"
    )
    params = StdioServerParameters(command=executable("cts-mcp"), args=["--root", str(directory)])
    async with Client(params, read_timeout_seconds=60) as session:
        tools = [tool.name for tool in (await session.list_tools()).tools]
        protocol = session.protocol_version
        server = session.server_info
        if server is None:
            raise RuntimeError("Missing server identity")
        engine = server.version
        result = await session.call_tool("inspect_document", {"path": source.name})
        require(
            not result.is_error and result.structured_content == inspected, "Inspection diverged"
        )
        result = await session.call_tool("clean_document", {"path": source.name})
        require(not result.is_error and result.structured_content is not None, "MCP clean failed")
        require(
            result.structured_content["text"].encode() == (directory / "cleaned.txt").read_bytes(),
            "Clean output diverged",
        )
        result = await session.call_tool(
            "convert_document", {"path": source.name, "output": "agent.docx"}
        )
        require(
            not result.is_error and result.structured_content is not None, "MCP conversion failed"
        )
        agent = result.structured_content
        check = await session.call_tool("inspect_document", {"path": "agent.docx"})
        require(
            not check.is_error and len(check.structured_content["formulas"]) == 3, "Reimport failed"
        )
        denied = await session.call_tool("inspect_document", {"path": "../outside.md"})
        require(
            denied.is_error and denied.structured_content["code"] == "invalid_path",
            "Unsafe path accepted",
        )

    files = {}
    for report in (direct, after, agent):
        artifact = report["artifact"]
        name = artifact["path"]
        files[name] = inspect_word(directory / name)
        require(files[name]["sha256"] == artifact["sha256"], f"{name}: hash mismatch")
    return {
        "status": "PASS",
        "sample": {"name": source.name, "sha256": sha256(source)},
        "environment": {
            "platform": platform.system(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "mcp_sdk": version("mcp"),
            "engine": engine,
        },
        "mcp": {
            "protocol": protocol,
            "tools": tools,
            "denied_path": denied.structured_content["code"],
        },
        "cli_mcp": {"identical_inspection": True, "identical_clean_utf8": True},
        "inspection": inspected,
        "clean": cleaned,
        "verified_word_files": files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New or empty directory")
    directory = parser.parse_args().output.resolve()
    evidence = asyncio.run(run(directory))
    with (directory / "evidence.json").open("x", encoding="utf-8") as stream:
        json.dump(evidence, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({"status": evidence["status"], "report": str(directory / "evidence.json")}))


if __name__ == "__main__":
    main()
