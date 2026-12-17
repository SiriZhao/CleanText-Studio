from cleantext_studio.cleaners import clean_text
from cleantext_studio.models import CleanOptions, LinkMode, ListMode


def test_inline_markers_and_images() -> None:
    result = clean_text("***粗斜体*** **粗体** *斜体* `代码` ![说明](x.png)")
    assert result.text == "粗斜体 粗体 斜体 代码 说明"


def test_link_modes() -> None:
    source = "[官网](https://example.com)"
    assert clean_text(source).text == "官网"
    assert (
        "https://example.com"
        in clean_text(source, CleanOptions(link_mode=LinkMode.TEXT_AND_URL)).text
    )
    assert clean_text(source, CleanOptions(link_mode=LinkMode.KEEP_MARKDOWN)).text == source


def test_keep_markdown_preserves_structure_during_prose_cleanup() -> None:
    source = "1. Keep $x_i$.\n2. Check [protocol](https://example.org).\n\n---\n\n> **Quote**\n\n  - 東京"
    options = CleanOptions(remove_markdown=False)
    result = clean_text(source, options)
    assert result.text == source
    assert clean_text(result.text, options).text == result.text
    assert result.stats.list_items_detected == 3
    assert [b.ordered_index for b in result.blocks if b.ordered_index] == [1, 2]
    assert result.blocks[-1].list_level == 1
    assert result.blocks[-1].text == "東京"
    assert (
        clean_text(
            "3. **Keep**", CleanOptions(remove_markdown=False, list_mode=ListMode.REMOVE_MARKERS)
        ).text
        == "**Keep**"
    )


def test_long_numeric_identifier_is_not_converted_to_a_list_index() -> None:
    source = "9" * 5000 + ". Keep the identifier."
    assert clean_text(source).text == source
