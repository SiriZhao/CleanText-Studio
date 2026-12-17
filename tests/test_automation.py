"""The automation interface must use the real desktop parser and serialize native Word objects."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pytest
from docx import Document

from cleantext_studio.automation.contracts import MAX_TEXT, Clean, Convert, Inspect, Rejected
from cleantext_studio.automation.files import Access, publish
from cleantext_studio.automation.service import process
from cleantext_studio.cleaners import clean_text

SAMPLE = Path(__file__).resolve().parents[1] / "evaluation/showcase/field-notes.md"


def cli(*args: str, stdin: str = "", code: int = 0) -> dict:
    result = subprocess.run(
        [sys.executable, "-m", "cleantext_studio.automation.cli", *args],
        input=stdin.encode(),
        capture_output=True,
        timeout=45,
        check=False,
    )
    assert result.returncode == code, (result.stdout, result.stderr)
    assert len(result.stdout.splitlines()) == 1
    return json.loads(result.stdout)


def test_clean_matches_desktop_and_rejects_unknown_options() -> None:
    text = SAMPLE.read_text(encoding="utf-8")
    result = cli("clean", "-", stdin=text)
    assert result["text"] == clean_text(text).text
    assert "東京" in result["text"] and "القاهرة" in result["text"]
    assert result["ok"] and result["version"] == 1 and result["changes"]
    keep = cli("clean", "-", "--options", '{"remove_emoji":false}', stdin="hello 🚀")
    assert "🚀" in keep["text"]
    error = cli("clean", "-", "--options", '{"secret_key":"hidden"}', code=2)
    assert error["code"] == "usage" and "hidden" not in json.dumps(error)


def test_cli_uses_native_geometry_and_omml(tmp_path: Path) -> None:
    output = tmp_path / "命令行.docx"
    report = cli("convert", str(SAMPLE), "-o", str(output))
    assert report["artifact"]["sha256"] == hashlib.sha256(output.read_bytes()).hexdigest()
    assert report["artifact"]["bytes"] == output.stat().st_size
    assert report["counts"]["table"] == 1
    assert report["tables"][0]["rows"] == 3 and report["tables"][0]["columns"] == 3
    assert [f["cell"] for f in report["formulas"] if "cell" in f] == [[1, 1], [2, 1]]
    with ZipFile(output) as docx:
        tree = ET.fromstring(docx.read("word/document.xml"))
    assert len(tree.findall(".//{*}tbl")) == 1
    assert len(tree.findall(".//{*}oMath")) == 3
    assert tree.find(".//{*}tc//{*}oMath//{*}f//{*}rad") is not None
    assert tree.find(".//{*}nary") is not None
    cell = Document(output).tables[0].cell(1, 2)
    assert cell.text == "a|b" and cell.paragraphs[0].runs[0].style.name == "InlineCode"
    inspected = cli("inspect", str(output))
    assert len(inspected["formulas"]) == 3
    assert all(f["parsed"] for f in inspected["formulas"])
    assert inspected["blocks"].index("heading") < inspected["blocks"].index("table")
    assert cli("convert", str(SAMPLE), "-o", str(output), code=3)["code"] == "conflict"
    assert report["artifact"]["sha256"] == hashlib.sha256(output.read_bytes()).hexdigest()


def test_batch_reports_conflicts_without_aborting_later_inputs(tmp_path: Path) -> None:
    source = tmp_path / "final.md"
    source.write_text("**Finished**", encoding="utf-8")
    out = tmp_path / "out"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "cleantext_studio.automation.cli",
            "batch",
            "--target",
            "txt",
            "-d",
            str(out),
            str(SAMPLE),
            str(SAMPLE),
            str(source),
        ],
        capture_output=True,
        timeout=45,
        check=False,
    )
    assert result.returncode == 3, (result.stdout, result.stderr)
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert [row["batch"]["index"] for row in rows] == [1, 2, 3]
    assert all(row["batch"]["total"] == 3 for row in rows)
    assert rows[0]["ok"] and rows[1]["code"] == "conflict" and rows[2]["ok"]
    assert (out / "final.txt").read_text(encoding="utf-8") == "Finished"


def test_native_merge_coordinates_and_markdown(tmp_path: Path) -> None:
    source = tmp_path / "merged.docx"
    document = Document()
    table = document.add_table(rows=3, cols=3)
    table.cell(0, 0).merge(table.cell(1, 1)).text = "αβ"
    table.cell(2, 2).text = "end"
    document.save(str(source))
    inspected, _ = process(Inspect(path=source.name), Access(root=tmp_path), tmp_path)
    assert inspected.tables[0].columns == 3
    assert inspected.tables[0].merges[0].model_dump() == {
        "row": 0,
        "column": 0,
        "rows": 2,
        "columns": 2,
    }
    result, _ = process(Convert(path=source.name, target="md"), Access(root=tmp_path), tmp_path)
    assert result.text and "αβ" in result.text and "end" in result.text
    assert 'rowspan="2"' in result.text and 'colspan="2"' in result.text
    assert result.diagnostics


def test_node_diagnostics_and_bounded_details(tmp_path: Path) -> None:
    raw = r"Secret preface $\unknowncommand{x}$"
    result, _ = process(Inspect(text=raw), Access(), tmp_path)
    assert result.formulas[0].expression == r"\unknowncommand{x}"
    assert not result.formulas[0].parsed
    assert any(d.code == "math:safe_fallback" and d.line == 1 for d in result.diagnostics)
    assert "Secret preface" not in result.model_dump_json()
    many, _ = process(Inspect(text="$x^2$ " * 66), Access(), tmp_path)
    assert many.counts["inline_math"] == 66
    assert len(many.formulas) == 64 and many.truncated


def test_limits_corrupt_input_and_private_errors(tmp_path: Path) -> None:
    access = Access(root=tmp_path)
    with pytest.raises(Rejected, match="size_limit"):
        process(Clean(text="é" * (MAX_TEXT // 2 + 1)), access, tmp_path)
    for name, data, code in (
        ("bad.docx", b"PK private malformed bytes", "invalid_docx"),
        ("private.txt", b"\xff", "invalid_text"),
        ("huge.md", b"x" * (MAX_TEXT + 1), "size_limit"),
        ("bad.doc", b"legacy", "invalid_format"),
    ):
        (tmp_path / name).write_bytes(data)
        with pytest.raises(Rejected, match=code) as error:
            process(Inspect(path=name), access, tmp_path)
        assert "private" not in str(error.value) and str(tmp_path) not in str(error.value)


@pytest.mark.parametrize(
    "path",
    [
        "../outside.md",
        r"..\outside.md",
        r"C:\a.txt",
        "/root/doc.txt",
        "sub/probe.txt",
        "foo.txt:bar.txt",
        ".hidden.md",
        "NUL.txt",
        "LPT1.txt",
        "weird.txt ",
        "a\0.txt",
    ],
)
def test_flat_scope_rejects_path_aliases(path: str, tmp_path: Path) -> None:
    with pytest.raises(Rejected, match="invalid_path"):
        Access(root=tmp_path).resolve(path)


def test_hardlinks_and_symlinks_are_not_read(tmp_path: Path) -> None:
    scope = tmp_path / "scope"
    scope.mkdir()
    source = tmp_path / "outside.md"
    source.write_text("external")
    os.link(source, scope / "hard.md")
    with pytest.raises(Rejected, match="invalid_path"):
        process(Inspect(path="hard.md"), Access(root=scope), tmp_path)
    if os.name != "nt":
        (scope / "sym.md").symlink_to(source)
        with pytest.raises(Rejected, match="invalid_path"):
            process(Inspect(path="sym.md"), Access(root=scope), tmp_path)


def test_concurrent_writers_have_exactly_one_winner(tmp_path: Path) -> None:
    path = tmp_path / "choice.md"

    def attempt(data: bytes) -> bytes | None:
        try:
            publish(path, data)
        except Rejected as exc:
            assert exc.error.code == "conflict"
            return None
        return data

    with ThreadPoolExecutor(max_workers=4) as pool:
        winners = list(filter(None, pool.map(attempt, [b"first", b"second", b"third", b"fourth"])))
    assert winners == [path.read_bytes()]
    assert list(tmp_path.iterdir()) == [path]
