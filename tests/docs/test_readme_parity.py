"""All localized project pages expose concise, useful product sections."""

from pathlib import Path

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
    "toc",
    "getting-started",
    "scenarios",
    "conversion",
    "examples",
    "architecture",
    "faq",
    "contribute",
    "limitations",
    "whats-new",
    "showcase",
    "quality",
}


def test_readme_topic_parity() -> None:
    root = Path(__file__).parents[2]
    readme_files = (
        "README.md",
        "README.zh-CN.md",
        "README.zh-TW.md",
        "README.ja.md",
        "README.ko.md",
        "README.es.md",
        "README.fr.md",
        "README.de.md",
        "README.pt-BR.md",
        "README.ru.md",
        "README.ar.md",
        "README.hi.md",
    )
    assert len(readme_files) == 12
    for name in readme_files:
        content = (root / name).read_text(encoding="utf-8").casefold()
        assert "<!-- topic:product -->" in content, name
        for topic in REQUIRED_TOPICS - {"product"}:
            assert f"<!-- topic:{topic} -->" in content, (name, topic)
