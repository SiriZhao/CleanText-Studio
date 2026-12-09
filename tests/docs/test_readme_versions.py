"""README release facts and screenshot references stay current and in sync."""

import re
from pathlib import Path

ROOT = Path(__file__).parents[2]
README_FILES = (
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


def _scalar(config: str, key: str) -> str:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.+?)\s*$", config)
    assert match, f"missing {key} in release.yml"
    return match.group(1)


def _language_entries(config: str) -> list[tuple[str, str, str, str]]:
    entries = re.findall(
        r"(?ms)^- file: (README[^\n]+)\n"
        r"  label: ([^\n]+)\n"
        r"  hero: ([^\n]+)\n"
        r"  latest_label: ([^\n]+)\n"
        r"  candidate_label: ([^\n]+)",
        config,
    )
    assert len(entries) == 12
    return entries


def test_readmes_use_version_independent_screenshots_and_current_release() -> None:
    locale_config = (ROOT / "docs/readme/locales.yml").read_text(encoding="utf-8")
    release_config = (ROOT / "docs/readme/release.yml").read_text(encoding="utf-8")
    locales = _language_entries(locale_config)
    latest = _scalar(release_config, "latest_release")
    version = _scalar(release_config, "application_version")
    release_status = _scalar(release_config, "release_status")
    assert len(README_FILES) == len(locales) == 12

    for name in README_FILES:
        content = (ROOT / name).read_text(encoding="utf-8")
        locale = next(item for item in locales if item[0] == name)
        assert f"assets/screenshots/current/{locale[2]}" in content
        for other_name, label, _hero, _latest, _candidate in locales:
            assert f'href="{other_name}">{label}</a>' in content
        assert latest in content
        if release_status == "candidate":
            candidate_label = locale[4]
            assert f"**CleanText Studio v{version} {candidate_label}**" in content
            assert f"/releases/tag/v{version}" not in content
        else:
            tag_url = _scalar(release_config, "tag_release")
            release_tag = _scalar(release_config, "release_tag")
            assert f"({tag_url})" in content
            assert f"**CleanText Studio {version}**" in content
            assert f"[{release_tag}]({tag_url})" in content
        assert "assets/screenshots/v2.5.5/" not in content
        assert len(content.splitlines()) >= 180
        for marker in (
            "toc", "getting-started", "scenarios", "conversion", "examples",
            "architecture", "faq", "contribute", "limitations",
        ):
            assert f"<!-- topic:{marker} -->" in content, (name, marker)

    assert release_status in {"candidate", "stable"}
