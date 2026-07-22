from pathlib import Path

from cleantext_studio.math import MathParseStatus, MathSpanScanner

FIXTURE = Path("tests/fixtures/v1.6.0/opinion-dynamics-source.txt")


def test_opinion_dynamics_source_has_172_lossless_math_spans() -> None:
    spans = MathSpanScanner().scan(FIXTURE.read_text(encoding="utf-8"))

    assert len(spans) == 172
    assert sum(span.inline_or_block == "inline" for span in spans) == 149
    assert sum(span.inline_or_block == "block" for span in spans) == 23
    assert len({span.node_id for span in spans}) == 172
    assert all(span.parse_status == MathParseStatus.NATIVE_AST for span in spans)
    assert [span.equation_number for span in spans if span.equation_number] == [
        f"({index})" for index in range(1, 24)
    ]


def test_opinion_dynamics_math_commands_are_preserved_in_source_nodes() -> None:
    spans = MathSpanScanner().scan(FIXTURE.read_text(encoding="utf-8"))
    source = "\n".join(span.source_latex for span in spans)

    for command in (
        r"\partial",
        r"\iint",
        r"\sum",
        r"\int",
        r"\mathbb",
        r"\mathcal",
        r"\langle",
        r"\Rightarrow",
        r"\text",
    ):
        assert command in source
