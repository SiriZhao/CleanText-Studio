"""Independent expectations for the desktop library and WebAssembly corpus."""

import json
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from cleantext_studio.cleaners import clean_text
from cleantext_studio.cleaners.tables import TableCellCleaningPipeline, parse_table, split_row
from cleantext_studio.document.tables import TableDetector
from cleantext_studio.document.tables.native import library, scan_tables
from cleantext_studio.models import CleanOptions

SAMPLES = Path(__file__).parents[3] / "evaluation/showcase"


@pytest.mark.parametrize(
    "case", json.loads((SAMPLES / "regions.json").read_text("utf8")), ids=lambda c: c["id"]
)
def test_shared_regions(case):
    assert library().cts_abi() == 1
    detected = scan_tables(case["text"])
    if not case["kind"]:
        assert detected == []
        return
    (table,) = detected
    assert table["kind"] == case["kind"]
    assert (table["start"], table["end"]) == (0, case["rows"])
    assert table["recovered"] is case["recovered"]
    assert [len(r) for r in table["rows"]] == [case["columns"]] * case["rows"]


def test_combination_and_idempotence():
    text = (SAMPLES / "field-notes.md").read_text("utf8")
    result = clean_text(text)
    assert result.text == clean_text(result.text).text
    assert result.stats.tables_detected == 1
    assert result.stats.formulas_detected == 3
    assert result.structure_report["source_math_nodes"] == 3
    assert result.structure_report["dropped_math_nodes"] == 0
    assert any(w.kind == "table:inferred_divider" and w.line == 5 for w in result.residuals)
    assert "0.025 mg" in result.text and "🚀" not in result.text
    assert "$not_math$" in result.text
    assert "東京 / القاهرة / café" in result.text


def test_quoted_csv_tsv_and_ragged_columns():
    csv = clean_text('Label,Value\n"Acme, Inc.",0.05\n日本,42')
    table = next(b.table for b in csv.blocks if b.table)
    assert table.rows == [["Acme, Inc.", "0.05"], ["日本", "42"]]
    assert table.source_type == "csv"
    for prose in ["A,B\nC,D\nHello,world", 'a,b\n"oops,3\nx,1', "a,b\n1,2\n3,4,5", "a,2\n1,2\n3,4"]:
        assert not TableDetector().detect(prose.splitlines())
    table = parse_table(["a\tb\tc", "x\t\t"])
    assert table.rows == [["x", "", ""]]
    ragged = clean_text("|a|b|\n|-|-|\n|1|2|3|\n|4|5|")
    table = next(b.table for b in ragged.blocks if b.table)
    assert table.headers == ["a", "b", ""]
    assert table.rows == [["1", "2", "3"], ["4", "5", ""]]
    assert any(w.kind == "malformed_table" for w in ragged.residuals)
    assert parse_table([]) is None and parse_table(["foo", "bar"]) is None


def test_html_spans_are_bounded_before_allocation():
    for attribute in ['rowspan="999999999"', 'colspan="100000000"']:
        with pytest.raises(ValueError, match="grid"):
            parse_table([f"<table><tr><th {attribute}>A</th><th>B</th></tr></table>"])
    source = (
        '<table><tr><th rowspan="2" colspan="2">A</th><th>B</th></tr><tr><td>Z</td></tr></table>'
    )
    table = parse_table([source])
    assert table.headers == ["A", "", "B"] and table.rows == [["", "", "Z"]]
    assert table.header_cells[1].merge_origin == (0, 0)
    assert table.cell_rows[0][1].merge_origin == (0, 0)
    assert parse_table(["<table></table>"]) is None
    with pytest.raises(ValueError, match="limits"):
        scan_tables("|a" * 1025)
    assert scan_tables("plain text") == []


def test_literal_and_math_boundaries():
    source = "قبل §$x$ **A**  B§ وبعد $y_i$ https://example.org/a__b__c?q=1!!".replace("§", chr(96))
    result = clean_text(source)
    assert result.text == source
    assert result.stats.formulas_detected == 1
    assert result.structure_report["source_math_nodes"] == 1
    code = "~~~js\nSure, $5.00\n\n|a|b|\n|-|-|\n~~~"
    assert clean_text(code, CleanOptions(clean_instructional_labels=True)).text == code
    assert not TableDetector().detect((code + "\na,b,c,d").splitlines())
    assert any(w.kind == "code:unclosed_fence" for w in clean_text("~~~\nx").residuals)
    assert split_row(r"|a\|b|$x\|y$|") == ["a|b", r"$x\|y$"]
    assert TableCellCleaningPipeline().clean("a<br>b") == "a\nb"


def test_unclosed_display_preserves_following_text():
    result = clean_text("$$ x + y\n\n# Notes\n\n|a|b|\n|-|-|\n|1|2|")
    assert any(w.kind == "math:unclosed_display" and w.line == 1 for w in result.residuals)
    assert "Notes" in result.text and result.stats.tables_detected == 1
    assert result.stats.display_formulas_detected == 0
    assert clean_text(r"\begin{matrix}a&b\end{matrix}" + "\n\nNext.").text.endswith("Next.")


@given(st.lists(st.text(alphabet="aé猫👁ش42🙂", min_size=1, max_size=12), min_size=2, max_size=12))
@settings(max_examples=75, deadline=None)
def test_pipe_roundtrip(values):
    assert split_row("|" + "|".join(values) + "|") == values


@pytest.mark.parametrize(
    "value", ["Price $1, tax $2", "$199", "€8.10 试用 $0.15/百万token", r"USD \$42"]
)
def test_currency_is_not_binding_math(value):
    r = clean_text(value)
    assert r.stats.formulas_detected == r.stats.formula_warnings == 0
    assert r.structure_report["source_math_nodes"] == 0
    assert r.text == value


def test_numeric_math_and_unmatched_delimiter():
    result = clean_text("Price $1, tax $2. Value $0$ and $2+3$.")
    assert result.stats.formulas_detected == 2
    assert result.stats.formula_warnings == 0
    example = clean_text("oops $\\frac{a}{$\n\nNext $x_i$.")
    assert any(
        w.kind == "math:safe_fallback" and w.line == 1 and w.column == 6 for w in example.residuals
    )
    assert example.structure_report["output_math_nodes"] == 2


def test_join_many_lines_retains_order_runs_and_original_span():
    source = "alpha text continues here\n" * 2000 + "ending fragment."
    result = clean_text(source)
    (block,) = result.blocks
    assert result.stats.merged_linebreaks == 2000
    assert len(block.runs) == 1
    assert block.text == block.runs[0].text == source.replace("\n", " ")
    assert block.original_text == source and block.source_end == 2000
    formula = clean_text("a long explanation includes $x_i$\nand then $y_j$ follows.")
    assert (
        formula.stats.formulas_detected == 2 and formula.structure_report["output_math_nodes"] == 2
    )
    assert "".join(r.text for r in formula.blocks[0].runs) == formula.text


def test_repeated_divider_and_price_columns():
    result = clean_text("|a|b|\n|-|-|\n|-|-|\n|$10|$20|")
    table = next(b.table for b in result.blocks if b.table)
    assert table.rows[-1] == ["$10", "$20"]
    assert result.stats.formulas_detected == 0
    assert any(w.kind == "malformed_table" for w in result.residuals)
