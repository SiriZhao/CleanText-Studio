from pathlib import Path

from docx import Document

from cleantext_studio.cleaners import clean_text
from cleantext_studio.exporters import export_docx_blocks
from cleantext_studio.models import CleanOptions


def test_docx_reopens_with_heading_list_table_and_chinese(tmp_path: Path) -> None:
    result = clean_text("## 项目\n\n- 农户\n\n|模块|功能|\n|-|-|\n|识别|诊断|")
    path = tmp_path / "验收.docx"
    export_docx_blocks(result.blocks, path)
    reopened = Document(path)
    assert len(reopened.tables) == 1
    assert "项目" in "".join(p.text for p in reopened.paragraphs)
    assert "农户" in "".join(p.text for p in reopened.paragraphs)


def test_kept_markdown_labels_are_not_doubled_in_word(tmp_path: Path) -> None:
    source = "1. Keep the raw series.\n2. Check protocol."
    result = clean_text(source, CleanOptions(remove_markdown=False))
    assert result.text == source
    path = tmp_path / "list.docx"
    export_docx_blocks(result.blocks, path)
    paragraphs = Document(path).paragraphs
    assert [p.text for p in paragraphs] == ["Keep the raw series.", "Check protocol."]
    assert all(p.style.name.startswith("List Number") for p in paragraphs)
