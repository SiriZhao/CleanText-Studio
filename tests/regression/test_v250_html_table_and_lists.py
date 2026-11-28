from __future__ import annotations

from cleantext_studio.cleaners import clean_text
from cleantext_studio.document.renderers.preview import PreviewRenderer
from cleantext_studio.models import CleanOptions, ListMode


def test_html_table_after_body_text_is_preserved_in_order() -> None:
    source = """# 一级标题
第一段正文
## 二级标题
第二段正文
<table>
<tr><th>唯一表头</th><th>状态</th></tr>
<tr><td>唯一单元格-A</td><td>通过</td></tr>
</table>
### 结尾标题
结尾段落
"""
    result = clean_text(source)
    assert result.text.count("第一段正文") == 1
    assert result.text.count("第二段正文") == 1
    assert "唯一单元格-A" in result.text
    assert result.stats.tables_preserved == 1
    tree = result.document_tree
    assert tree is not None
    node_kinds = [node.node_type.value for node in tree.children]
    assert node_kinds.index("table") > 0
    assert node_kinds.index("table") < max(index for index, kind in enumerate(node_kinds) if kind == "heading")
    preview = PreviewRenderer().render(tree)
    assert "唯一表头" in preview and "唯一单元格-A" in preview


def test_multiple_html_tables_and_contiguous_regions_keep_all_cells() -> None:
    source = "前文\n<table>\n<tr><td>表一-唯一</td><td>A</td></tr>\n</table>\n<table>\n<tr><td>表二-唯一</td><td>B</td></tr>\n</table>\n后文"
    result = clean_text(source)
    assert result.text.count("表一-唯一") == 1
    assert result.text.count("表二-唯一") == 1
    assert result.text.index("表一-唯一") < result.text.index("表二-唯一")
    assert result.text.index("前文") < result.text.index("表一-唯一") < result.text.index("后文")


def test_ordered_list_preview_does_not_duplicate_source_number() -> None:
    result = clean_text(
        "1. 第一项\n2. 第二项\n\n- 无序项",
        CleanOptions(list_mode=ListMode.KEEP, merge_fragments=False),
    )
    preview = PreviewRenderer().render(result.document_tree)
    assert "<ol>" in preview
    assert "<li>第一项</li>" in preview
    assert "<li>1. 第一项</li>" not in preview
