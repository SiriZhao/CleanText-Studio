from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile

import pytest

from cleantext_studio.cleaners import clean_text
from cleantext_studio.cleaners.tables import parse_table
from cleantext_studio.document_ast import DocumentAst, MathBlockNode, ParagraphNode, TableNode
from cleantext_studio.exporters import export_docx_blocks
from cleantext_studio.math import FormulaValidator, MathDetector, OMMLConverter
from cleantext_studio.models import TableCellType

FORMULAS = (
    r"\pi(x) \sim \frac{x}{\ln x}", r"e^{i\pi}+1=0", r"A=\pi r^2",
    r"\frac{d}{dx}e^x=e^x", r"P(A\cap B)=P(A)P(B)",
    r"y=\mathbf{w}^{\top}\mathbf{x}+b", r"\sigma(z)=\frac{1}{1+e^{-z}}",
    r"\mathcal{L}=-\sum_i y_i\log\hat{y}_i",
    r"\theta_{t+1}=\theta_t-\eta\nabla_\theta\mathcal{L}",
    r"(f*g)(t)=\int f(\tau)g(t-\tau)\,d\tau",
    r"\text{Attention}(Q,K,V)=\text{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V",
    r"\hat{x}=\frac{x-\mu}{\sqrt{\sigma^2+\epsilon}}",
    r"\alpha=\frac{e^2}{4\pi\varepsilon_0\hbar c}",
)


@pytest.mark.parametrize("formula", FORMULAS)
@pytest.mark.parametrize(
    "template",
    (
        "${formula}$", r"\({formula}\)", "中文说明：{formula}", "English label: {formula}",
        "模型使用 {formula} 进行预测。", "1. 公式：{formula}",
        "| 名称 | 表达式 |\n| --- | --- |\n| 验证 | ${formula}$ |", "$$\n{formula}\n$$",
    ),
)
def test_formula_matrix_preserves_math_boundaries(formula: str, template: str) -> None:
    """13 formulae × 8 contexts provide 104 non-skipped structural cases."""
    source = template.format(formula=formula)
    result = clean_text(source)
    assert result.stats.formulas_detected >= 1
    assert OMMLConverter().convert(formula).converted
    if "|" not in source and "$$" not in source:
        assert any(run.math is not None for block in result.blocks for run in block.runs)


def test_multiline_environment_is_a_native_math_block() -> None:
    source = "\\begin{aligned}\na &= b \\\\\nc &= d\n\\end{aligned}"
    result = clean_text(source)
    assert result.blocks[0].math is not None
    converted = OMMLConverter().convert(result.blocks[0].math.expression_source, display=True)
    assert converted.converted
    assert "m" in str(converted.element)


def test_table_cells_keep_runs_and_explicit_line_breaks() -> None:
    data = parse_table([
        "| 项目 | 表达式 |", "| --- | --- |",
        r"| 更新 | 第一行<br>$\theta_{t+1}=\theta_t-\eta\nabla_\theta\mathcal{L}$ |",
    ])
    assert data is not None
    cell = data.cell_at(0, 1)
    assert cell.cell_type == TableCellType.MULTILINE
    assert "\n" in cell.text
    assert any(run.math is not None for run in cell.runs)


def test_document_ast_preserves_table_math_and_following_paragraph() -> None:
    source = "| 名称 | 公式 |\n| --- | --- |\n| 能量 | $E=mc^2$ |\n\n$$\\frac{a}{b}$$\n\n表格和公式之后的说明。"
    nodes = DocumentAst.from_blocks(clean_text(source).blocks).nodes
    assert any(isinstance(node, TableNode) for node in nodes)
    assert any(isinstance(node, MathBlockNode) for node in nodes)
    assert any(isinstance(node, ParagraphNode) and "说明" in node.block.text for node in nodes)


def test_docx_table_and_math_have_no_supported_latex_residue(tmp_path: Path) -> None:
    source = Path("tests/fixtures/formula_table/mirror_of_data_v153.md").read_text(encoding="utf-8")
    result = clean_text(source)
    path = tmp_path / "mirror.docx"
    export_docx_blocks(result.blocks, path)
    with ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8")
    assert "<w:tbl" in xml and "<m:oMath" in xml
    for residue in (r"\frac", r"\theta", r"\mathcal", r"\text", r"\sqrt"):
        assert residue not in xml


def test_formula_validator_never_silently_accepts_a_malformed_formula() -> None:
    validation = FormulaValidator().validate(r"\frac{x}{")
    assert not validation.valid
    converted = OMMLConverter().convert(r"\frac{x}{")
    assert not converted.converted
    assert converted.fallback_text.startswith(FormulaValidator.failure_marker)


def test_urls_paths_and_code_are_not_math_candidates() -> None:
    detector = MathDetector()
    for text in ("https://example.test/a?x=1", r"C:\work\formula.py", "const x = 1;"):
        assert detector.detect_inline(text) == []
