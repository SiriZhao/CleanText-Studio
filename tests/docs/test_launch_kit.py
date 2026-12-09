"""Keep community-facing launch material complete and professionally scoped."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]


def test_product_readmes_have_current_positioning_and_no_launch_archive_links() -> None:
    readmes = sorted(ROOT.glob("README*.md"))
    assert len(readmes) == 12
    for path in readmes:
        content = path.read_text(encoding="utf-8")
        assert "<!-- topic:product -->" in content
        assert "<!-- topic:privacy -->" in content
        assert "<!-- topic:developer -->" in content
        assert not re.search(r"docs/launch/|v1\.5\.0 launch", content, re.IGNORECASE)


def test_discussion_templates_and_label_guide_exist() -> None:
    templates = ROOT / ".github" / "DISCUSSION_TEMPLATE"
    assert {path.name for path in templates.glob("*.md")} == {"ideas.md", "help.md", "showcase.md"}
    labels = (ROOT / ".github" / "labels.md").read_text(encoding="utf-8")
    assert "good first issue" in labels
    assert "help wanted" in labels
