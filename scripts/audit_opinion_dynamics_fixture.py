from __future__ import annotations

import json
import re
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.ast import DocumentNode, DocumentTree, NodeType
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.exporters import DocxRenderer
from cleantext_studio.math import MathSpanScanner

ROOT = Path(__file__).parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "v1.6.0" / "opinion-dynamics-source.txt"
BROKEN = (
    ROOT
    / "tests"
    / "fixtures"
    / "v1.6.0"
    / "opinion-dynamics-broken-reference.docx"
)
OUTPUT = ROOT / "dist" / "verification" / "v1.6.0"
BENCHMARKS = ROOT / "docs" / "benchmarks"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
LATEX_COMMAND = re.compile(r"\\(?:[A-Za-z]+|[,;:!])")
FAILURE_MARKERS = ("[公式解析失败]", "[鍏紡瑙ｆ瀽澶辫触]")


def _walk(node: DocumentNode):
    yield node
    for child in node.children:
        yield from _walk(child)


def _math_nodes(tree: DocumentTree) -> list[DocumentNode]:
    return [
        node
        for node in _walk(tree)
        if node.node_type in {NodeType.INLINE_MATH, NodeType.MATH_BLOCK}
    ]


def _tables(tree: DocumentTree) -> list[DocumentNode]:
    return [node for node in tree.children if node.node_type == NodeType.TABLE]


def _table_dimensions(tree: DocumentTree) -> list[list[int]]:
    return [
        [len(table.children), max((len(row.children) for row in table.children), default=0)]
        for table in _tables(tree)
    ]


def _docx_xml(path: Path) -> tuple[etree._Element, str]:
    with ZipFile(path) as archive:
        data = archive.read("word/document.xml")
    return etree.fromstring(data), data.decode("utf-8")


def _docx_dimensions(root: etree._Element) -> list[list[int]]:
    result: list[list[int]] = []
    for table in root.xpath(".//w:tbl", namespaces=NS):
        rows = table.xpath("./w:tr", namespaces=NS)
        result.append(
            [len(rows), max((len(row.xpath("./w:tc", namespaces=NS)) for row in rows), default=0)]
        )
    return result


def _docx_text(root: etree._Element) -> str:
    return "".join(root.xpath(".//w:t/text()", namespaces=NS))


def _docx_raw_latex_runs(root: etree._Element) -> list[str]:
    return [
        text
        for text in root.xpath(".//w:t/text()", namespaces=NS)
        if LATEX_COMMAND.search(text)
    ]


def _table_ranges(source: str) -> list[tuple[int, int]]:
    ranges: list[tuple[int, int]] = []
    lines = source.splitlines(keepends=True)
    offset = 0
    start: int | None = None
    end = 0
    for line in lines:
        table_line = line.strip().startswith("|") and line.strip().endswith("|")
        if table_line:
            if start is None:
                start = offset
            end = offset + len(line)
        elif start is not None:
            ranges.append((start, end))
            start = None
        offset += len(line)
    if start is not None:
        ranges.append((start, end))
    return ranges


def _write_baseline(source: str) -> dict[str, object]:
    spans = MathSpanScanner().scan(source)
    broken_root, broken_xml = _docx_xml(BROKEN)
    source_dimensions = [[3, 3], [6, 5], [6, 4]]
    broken_dimensions = _docx_dimensions(broken_root)
    table_ranges = _table_ranges(source)
    table_math = sum(
        any(start <= span.source_start < end for start, end in table_ranges) for span in spans
    )
    broken_text = _docx_text(broken_root)
    failure_count = sum(broken_text.count(marker) for marker in FAILURE_MARKERS)
    exported_math = int(broken_root.xpath("count(.//m:oMath)", namespaces=NS))
    baseline: dict[str, object] = {
        "source_math_span_count": len(spans),
        "inline_math_count": sum(span.inline_or_block == "inline" for span in spans),
        "block_math_count": sum(span.inline_or_block == "block" for span in spans),
        "source_table_count": len(source_dimensions),
        "source_table_dimensions": source_dimensions,
        "exported_table_dimensions": broken_dimensions,
        "table_math_span_count": table_math,
        "exported_math_node_count": exported_math,
        "raw_latex_count": len(_docx_raw_latex_runs(broken_root)),
        "failure_marker_count": failure_count,
        "dropped_math_span_count": len(spans) - exported_math - failure_count,
        "duplicated_math_span_count": None,
        "moved_math_span_count": None,
        "legacy_node_mapping_available": False,
        "table_row_loss": sum(
            max(0, expected[0] - actual[0])
            for expected, actual in zip(source_dimensions, broken_dimensions, strict=False)
        ),
        "table_column_loss": sum(
            max(0, expected[1] - actual[1])
            for expected, actual in zip(source_dimensions, broken_dimensions, strict=False)
        ),
        "table_cell_loss": sum(
            max(0, expected[0] * expected[1] - actual[0] * actual[1])
            for expected, actual in zip(source_dimensions, broken_dimensions, strict=False)
        ),
        "broken_document_xml_bytes": len(broken_xml.encode("utf-8")),
    }
    BENCHMARKS.mkdir(parents=True, exist_ok=True)
    (BENCHMARKS / "v1.6.0-opinion-dynamics-baseline.json").write_text(
        json.dumps(baseline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# v1.6.0 opinion-dynamics failure baseline",
        "",
        "Generated from the immutable source fixture and the user-provided broken DOCX.",
        "Counts are scanner/XML observations, not values copied from the document narrative.",
        "",
        "| Metric | Baseline |",
        "|---|---:|",
    ]
    lines.extend(f"| `{key}` | {value} |" for key, value in baseline.items())
    lines.extend(
        [
            "",
            "The legacy DOCX has no stable source node IDs, so duplicate and moved counts are",
            "reported as `null` instead of inventing certainty. The repaired export is gated by",
            "an exact source/Preview/DOCX node-ID sequence comparison.",
            "",
        ]
    )
    (BENCHMARKS / "v1.6.0-opinion-dynamics-baseline.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return baseline


def _serialize_node(node: DocumentNode) -> dict[str, object]:
    return {
        "node_id": node.node_id,
        "node_type": node.node_type.value,
        "source_range": list(node.source_range),
        "normalized_text": node.normalized_text,
        "children": [_serialize_node(child) for child in node.children],
    }


def audit(*, strict: bool = True) -> dict[str, object]:
    source = FIXTURE.read_text(encoding="utf-8")
    baseline = _write_baseline(source)
    spans = MathSpanScanner().scan(source)
    result = clean_text(source)
    tree = result.document_tree
    if tree is None:
        raise AssertionError("cleaning result has no DocumentTree")
    nodes = _math_nodes(tree)
    source_ids = [span.node_id for span in spans]
    output_ids = [node.node_id for node in nodes]
    preview = PreviewRenderer().render(tree)
    preview_ids = re.findall(r'data-math-node-id="([^"]+)"', preview)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    result_docx = OUTPUT / "opinion-dynamics-result.docx"
    renderer = DocxRenderer()
    document = renderer.render_tree(tree)
    document.save(result_docx)
    docx_root, docx_xml = _docx_xml(result_docx)
    docx_ids = renderer.math_node_ids
    dimensions = _table_dimensions(tree)
    docx_dimensions = _docx_dimensions(docx_root)
    table_math_nodes = [
        node
        for node in nodes
        if getattr(node.metadata.get("source_math_node"), "table_id", None)
    ]
    failure_count = sum(docx_xml.count(marker) + preview.count(marker) for marker in FAILURE_MARKERS)
    raw_latex = _docx_raw_latex_runs(docx_root)
    dropped = len(set(source_ids) - set(output_ids))
    duplicated = len(output_ids) - len(set(output_ids))
    moved = sum(a != b for a, b in zip(source_ids, output_ids, strict=False)) + abs(
        len(source_ids) - len(output_ids)
    )
    placeholders = sum(
        token in preview or token in docx_xml
        for token in ("CTSMATH", "<<<CTS_MATH", "__MATH_")
    )
    report: dict[str, object] = {
        "source_math_node_count": len(source_ids),
        "output_math_node_count": len(output_ids),
        "preview_math_node_count": len(preview_ids),
        "docx_math_node_count": len(docx_ids),
        "native_omml_count": renderer.formulas_as_omml,
        "fallback_count": renderer.formulas_as_text,
        "dropped_math_node_count": dropped,
        "duplicated_math_node_count": duplicated,
        "moved_math_node_count": moved,
        "failure_marker_count": failure_count,
        "supported_raw_latex_count": len(raw_latex),
        "placeholder_residue_count": placeholders,
        "source_table_dimensions": baseline["source_table_dimensions"],
        "ast_table_dimensions": dimensions,
        "docx_table_dimensions": docx_dimensions,
        "table_math_node_count": len(table_math_nodes),
        "table_row_loss": 0 if dimensions == baseline["source_table_dimensions"] else 1,
        "table_column_loss": 0 if dimensions == baseline["source_table_dimensions"] else 1,
        "table_cell_loss": 0 if dimensions == baseline["source_table_dimensions"] else 1,
        "preview_docx_id_sets_equal": set(preview_ids) == set(docx_ids) == set(source_ids),
        "preview_docx_id_order_equal": preview_ids == docx_ids == source_ids,
        "all_source_parse_statuses": sorted({span.parse_status.value for span in spans}),
        "raw_latex_runs": raw_latex,
    }
    (OUTPUT / "opinion-dynamics-preview.html").write_text(preview, encoding="utf-8")
    (OUTPUT / "opinion-dynamics-structure.json").write_text(
        json.dumps(_serialize_node(tree), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (OUTPUT / "opinion-dynamics-parity.json").write_text(
        json.dumps(
            {
                "source_node_ids": source_ids,
                "preview_node_ids": preview_ids,
                "docx_node_ids": docx_ids,
                "report": report,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    audit_lines = [
        "# Opinion-dynamics v1.6.0 audit",
        "",
        "Generated by `python scripts/audit_opinion_dynamics_fixture.py`.",
        "",
        "| Metric | Result |",
        "|---|---:|",
    ]
    audit_lines.extend(
        f"| `{key}` | {value} |" for key, value in report.items() if key != "raw_latex_runs"
    )
    (OUTPUT / "opinion-dynamics-audit.md").write_text(
        "\n".join(audit_lines) + "\n", encoding="utf-8"
    )
    if strict:
        assert len(source_ids) == len(output_ids) == len(preview_ids) == len(docx_ids) == 172
        assert len(set(output_ids)) == 172
        assert source_ids == output_ids == preview_ids == docx_ids
        assert renderer.formulas_as_omml == 172
        assert renderer.formulas_as_text == 0
        assert failure_count == 0
        assert not raw_latex
        assert placeholders == 0
        assert dimensions == docx_dimensions == [[3, 3], [6, 5], [6, 4]]
        assert report["table_row_loss"] == 0
        assert report["table_column_loss"] == 0
        assert report["table_cell_loss"] == 0
    return report


def main() -> int:
    report = audit(strict=True)
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
