"""Synchronize versioned Release facts in reviewed README files, offline."""

from __future__ import annotations

import re
from pathlib import Path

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


def read_release_facts() -> dict[str, str]:
    content = CONFIG.read_text(encoding="utf-8")
    keys = ("release_tag", "application_version", "latest_release", "tag_release", "release_status")
    facts: dict[str, str] = {}
    for key in keys:
        match = re.search(rf"(?m)^{re.escape(key)}:\s*(\S.*?)\s*$", content)
        if match is None:
            raise ValueError(f"{CONFIG.name}: missing scalar {key}")
        facts[key] = match.group(1)
    return facts


def read_locales() -> dict[str, dict[str, str]]:
    content = (ROOT / "docs" / "readme" / "locales.yml").read_text(encoding="utf-8")
    entries = re.findall(
        r"(?m)^- file: (README[^\r\n]+)\r?\n"
        r"  label: ([^\r\n]+)\r?\n"
        r"  hero: ([^\r\n]+)\r?\n"
        r"  latest_label: ([^\r\n]+)\r?\n"
        r"  candidate_label: ([^\r\n]+)",
        content,
    )
    if tuple(entry[0] for entry in entries) != README_FILES:
        raise ValueError("README locale inventory or order differs from the supported locale list")
    return {
        name: {"latest_label": latest, "candidate_label": candidate}
        for name, _label, _hero, latest, candidate in entries
    }


def sync_text(name: str, content: str, facts: dict[str, str], locale: dict[str, str]) -> str:
    label = locale["latest_label"]
    tag = str(facts["release_tag"])
    version = str(facts["application_version"])
    latest = str(facts["latest_release"])
    tag_url = str(facts["tag_release"])
    if facts.get("release_status") == "candidate":
        release_block = (
            f"**CleanText Studio v{version} {locale['candidate_label']}** · "
            f"[{label}]({latest})"
        )
    else:
        release_block = f"**CleanText Studio {version}** · [{tag}]({tag_url}) · [{label}]({latest})"
    content = re.sub(
        r"(?m)^<!-- release:begin -->.*?^<!-- release:end -->$",
        "<!-- release:begin -->\n"
        f"{release_block}\n"
        "<!-- release:end -->",
        content,
        flags=re.DOTALL,
    )
    if content.count("<!-- release:begin -->") != 1 or content.count("<!-- release:end -->") != 1:
        raise ValueError(f"{name}: expected exactly one bounded release block")
    return content.rstrip() + "\n"


def main() -> int:
    facts = read_release_facts()
    locales = read_locales()
    for name in README_FILES:
        path = ROOT / name
        before = path.read_text(encoding="utf-8")
        after = sync_text(name, before, facts, locales[name])
        if after != before:
            path.write_text(after, encoding="utf-8", newline="\n")
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
