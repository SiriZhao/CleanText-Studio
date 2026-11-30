"""Synchronize versioned Release facts in reviewed README files, offline."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).parents[2]
CONFIG = ROOT / "docs" / "readme" / "release.yml"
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


def sync_text(name: str, content: str, facts: dict[str, object]) -> str:
    locales = yaml.safe_load((ROOT / "docs" / "readme" / "locales.yml").read_text(encoding="utf-8"))
    label = next(item["latest_label"] for item in locales["languages"] if item["file"] == name)
    tag = str(facts["release_tag"])
    version = str(facts["application_version"])
    latest = str(facts["latest_release"])
    tag_url = str(facts["tag_release"])
    content = re.sub(
        r"(?m)^<!-- release:begin -->.*?^<!-- release:end -->$",
        "<!-- release:begin -->\n"
        f"**CleanText Studio {version}** · [{tag}]({tag_url}) · "
        f"[{label}]({latest})\n"
        "<!-- release:end -->",
        content,
        flags=re.DOTALL,
    )
    if content.count("<!-- release:begin -->") != 1 or content.count("<!-- release:end -->") != 1:
        raise ValueError(f"{name}: expected exactly one bounded release block")
    return content.rstrip() + "\n"


def main() -> int:
    facts = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    for name in README_FILES:
        path = ROOT / name
        before = path.read_text(encoding="utf-8")
        after = sync_text(name, before, facts)
        if after != before:
            path.write_text(after, encoding="utf-8", newline="\n")
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
