"""All localized project pages expose concise, useful product sections."""

from pathlib import Path

import yaml

REQUIRED_TOPICS = {
    "product",
    "why",
    "features",
    "desktop",
    "web",
    "download",
    "privacy",
    "developer",
    "license",
}


def test_readme_topic_parity() -> None:
    root = Path(__file__).parents[2]
    locales = yaml.safe_load(
        (root / "docs/readme/locales.yml").read_text(encoding="utf-8")
    )["languages"]
    assert len(locales) == 12
    for locale in locales:
        content = (root / locale["file"]).read_text(encoding="utf-8").casefold()
        assert "<!-- topic:product -->" in content, locale["file"]
        for topic in REQUIRED_TOPICS - {"product"}:
            assert f"<!-- topic:{topic} -->" in content, (locale["file"], topic)
