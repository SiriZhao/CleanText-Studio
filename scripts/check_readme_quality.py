"""Offline structural and source-backed checks for the localized READMEs."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).parents[1]
LOCALES = ROOT / "docs" / "readme" / "locales.yml"
RELEASE_CONFIG = ROOT / "docs" / "readme" / "release.yml"
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)|<img\b[^>]*\bsrc=[\"']([^\"']+)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)|<a\b[^>]*\bhref=[\"']([^\"']+)")
HEADING_RE = re.compile(r"(?m)^(#{1,6})\s+(.+?)\s*$")
TOPICS = ("product", "why", "features", "desktop", "web", "download", "privacy", "developer", "license")


def _yaml_scalar(path: Path, key: str) -> str:
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.+?)\s*$", path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"missing {key} in {path.relative_to(ROOT)}")
    return match.group(1)


def _languages() -> list[dict[str, str]]:
    content = LOCALES.read_text(encoding="utf-8")
    entries = re.findall(
        r"(?ms)^- file: (README[^\n]+)\n"
        r"  label: ([^\n]+)\n"
        r"  hero: ([^\n]+)\n"
        r"  latest_label: ([^\n]+)",
        content,
    )
    if len(entries) != 12:
        raise ValueError(f"expected 12 language entries in {LOCALES.relative_to(ROOT)}")
    return [
        {"file": name, "label": label, "hero": hero, "latest_label": latest}
        for name, label, hero, latest in entries
    ]


def _targets(pattern: re.Pattern[str], content: str) -> list[str]:
    return [
        next(group for group in match.groups() if group)
        for match in pattern.finditer(content)
    ]


def _errors_for(name: str, expected_hero: str, facts: dict[str, object]) -> list[str]:
    path = ROOT / name
    errors: list[str] = []
    if not path.is_file():
        return [f"missing {name}"]

    content = path.read_text(encoding="utf-8")
    if not content.endswith("\n"):
        errors.append(f"{name}: missing final newline")
    if content.count("```") % 2:
        errors.append(f"{name}: unbalanced fenced code blocks")
    if "\ufffd" in content or "�" in content:
        errors.append(f"{name}: contains Unicode replacement character")
    for tag in ("div", "p"):
        if len(re.findall(fr"<{tag}\b", content, re.IGNORECASE)) != len(
            re.findall(fr"</{tag}\s*>", content, re.IGNORECASE)
        ):
            errors.append(f"{name}: unbalanced <{tag}> tags")

    destinations = _targets(LINK_RE, content)
    for destination in destinations:
        target = destination.split("#", 1)[0]
        if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE):
            continue
        target_path = (ROOT / unquote(target)).resolve()
        if not target_path.is_relative_to(ROOT.resolve()) or not target_path.exists():
            errors.append(f"{name}: broken local link {destination}")
        elif target_path.is_file() and target_path.suffix.lower() == ".md" and "#" in destination:
            fragment = unquote(destination.split("#", 1)[1]).casefold()
            headings = {
                re.sub(r"[^\w-]+", "", heading.casefold()).replace(" ", "-")
                for _, heading in HEADING_RE.findall(target_path.read_text(encoding="utf-8"))
            }
            if fragment not in headings:
                errors.append(f"{name}: broken heading link {destination}")

    image_targets = _targets(IMAGE_RE, content)
    for destination in image_targets:
        if re.match(r"^[a-z][a-z0-9+.-]*:", destination, re.IGNORECASE):
            if destination.startswith("https://github.com/SiriZhao/CleanText-Studio/actions/"):
                continue
            errors.append(f"{name}: unexpected remote image {destination}")
            continue
        image_path = (ROOT / unquote(destination.split("#", 1)[0])).resolve()
        if not image_path.is_relative_to(ROOT.resolve()) or not image_path.is_file():
            errors.append(f"{name}: missing image {destination}")
        if destination.startswith("assets/screenshots/") and not destination.startswith(
            "assets/screenshots/current/"
        ):
            errors.append(f"{name}: screenshot path is not version independent")

    hero = f"assets/screenshots/current/{expected_hero}"
    if hero not in image_targets:
        errors.append(f"{name}: missing localized hero {hero}")

    latest = facts["latest_release"]
    tag_url = facts["tag_release"]
    version = facts["application_version"]
    tag = facts["release_tag"]
    if latest not in content or f"]({tag_url})" not in content:
        errors.append(f"{name}: missing latest and revision release links")
    locale_data = _languages()
    localized_label = next(item["latest_label"] for item in locale_data if item["file"] == name)
    if f"[{localized_label}]({latest})" not in content:
        errors.append(f"{name}: missing localized latest-release label")
    if not re.search(rf"\[{re.escape(tag)}\]\({re.escape(tag_url)}\)", content):
        errors.append(f"{name}: missing release-tag link")
    if f"**CleanText Studio {version}**" not in content:
        errors.append(f"{name}: incorrect application version")
    if any(marker in content for marker in ("v1.5.2", "v2.1.0", "v2.5.0")):
        errors.append(f"{name}: contains historical release narrative")
    if re.search(r"CleanText-Studio-v[\w.-]+-(?:Windows|macOS|Linux|Web)", content):
        errors.append(f"{name}: contains a versioned download asset filename")

    headings = [title for _, title in HEADING_RE.findall(content)]
    normalized = [re.sub(r"\W+", "", title.casefold()) for title in headings]
    if len(normalized) != len(set(normalized)):
        errors.append(f"{name}: duplicate headings")

    languages = _languages()
    required_files = {item["file"] for item in languages}
    navigation = {Path(destination.split("#", 1)[0]).name for destination in destinations}
    if missing := required_files - navigation:
        errors.append(f"{name}: missing language links {sorted(missing)}")
    for locale in languages:
        if f'href="{locale["file"]}">{locale["label"]}</a>' not in content:
            errors.append(f"{name}: incorrect language label for {locale['file']}")
    if name == "README.ar.md" and not content.lstrip().startswith('<div dir="rtl">'):
        errors.append(f"{name}: Arabic body must declare RTL direction")
    for topic in TOPICS:
        if f"<!-- topic:{topic} -->" not in content:
            errors.append(f"{name}: missing required section marker {topic}")
    return errors


def main() -> int:
    languages = _languages()
    readme_files = {item["file"]: item["hero"] for item in languages}
    discovered = {path.name for path in ROOT.glob("README*.md")}
    if discovered != set(readme_files):
        raise SystemExit(
            f"README inventory mismatch: expected {sorted(readme_files)}, "
            f"found {sorted(discovered)}"
        )
    facts = {
        key: _yaml_scalar(RELEASE_CONFIG, key)
        for key in ("latest_release", "tag_release", "application_version", "release_tag")
    }
    errors = [
        error
        for name, hero in readme_files.items()
        for error in _errors_for(name, hero, facts)
    ]
    if errors:
        raise SystemExit("README quality check failed:\n- " + "\n- ".join(errors))
    print(f"README quality OK: {len(readme_files)} localized pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
