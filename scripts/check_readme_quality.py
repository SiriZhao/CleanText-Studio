"""Strict quality gate for the twelve localized project homepages."""

from __future__ import annotations

import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[1]
MANIFEST = ROOT / "docs" / "readme-content-manifest.yml"
README_HEROES = {
    name: "cleanup-light.png"
    for name in (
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
}
VERSION = "v3.0.0"
LATEST = "https://github.com/SiriZhao/CleanText-Studio/releases/latest"
RELEASE_TAG = os.environ.get("CLEANTEXT_RELEASE_TAG", "").strip()
if RELEASE_TAG and RELEASE_TAG != VERSION:
    raise SystemExit(f"Unexpected release tag for this README set: {RELEASE_TAG}")
RELEASE = f"https://github.com/SiriZhao/CleanText-Studio/releases/tag/{VERSION}"
RELEASE_ARTIFACTS = {
    "CleanText-Studio-v3.0.0-Windows-x64-Setup.exe",
    "CleanText-Studio-v3.0.0-macOS-arm64.dmg",
    "CleanText-Studio-v3.0.0-Linux-x86_64.deb",
    "CleanText-Studio-v3.0.0-Web.zip",
    "CleanText-Studio-v3.0.0-Windows-BUILD_MANIFEST.json",
    "CleanText-Studio-v3.0.0-macOS-BUILD_MANIFEST.json",
    "CleanText-Studio-v3.0.0-Linux-BUILD_MANIFEST.json",
    "CleanText-Studio-v3.0.0-Web-BUILD_MANIFEST.json",
    "CleanText-Studio-v3.0.0-Web-SBOM.cdx.json",
    "SHA256SUMS.txt",
}
ARTIFACTS = RELEASE_ARTIFACTS if RELEASE_TAG else set()
REQUIRED_SHARED_IMAGES = {
    "cleanup-light.png",
    "ai-writing-dark.png",
}
NAVIGATION = {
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
}
FORBIDDEN = {
    "README_EN.md",
    "assets/demo.gif",
    "screenshots/v1.4",
    "screenshots/v1.5",
    "TODO",
    "ai-detector-bypass",
    "undetectable-ai",
    "plagiarism-bypass",
    "bypass AI detection",
}
IMAGE_RE = re.compile(
    r"(?:!\[[^\]]+\]\(|<img[^>]+src=[\"'])"
    r"(assets/screenshots/v3\.0\.0/[^\"')>\s]+\.png)"
)
MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
HTML_LINK_RE = re.compile(r"<a[^>]+href=[\"']([^\"']+)[\"']")
HEADING_RE = re.compile(r"(?m)^(#{1,3})\s+(.+?)\s*$")
WINDOWS_PATH_RE = re.compile(r"(?i)(?:[A-Z]:\\(?:Users|Documents|Downloads|CSDIY)\\)")

SCRIPT_REQUIREMENTS = {
    "README.zh-CN.md": re.compile(r"[\u4e00-\u9fff]"),
    "README.zh-TW.md": re.compile(r"[\u4e00-\u9fff]"),
    "README.ja.md": re.compile(r"[\u3040-\u30ff]"),
    "README.ko.md": re.compile(r"[\uac00-\ud7af]"),
    "README.ru.md": re.compile(r"[\u0400-\u04ff]"),
    "README.ar.md": re.compile(r"[\u0600-\u06ff]"),
    "README.hi.md": re.compile(r"[\u0900-\u097f]"),
}
LATIN_MARKERS = {
    "README.es.md": {"el", "la", "los", "las", "para", "con", "una", "que", "del"},
    "README.fr.md": {"le", "la", "les", "des", "pour", "avec", "une", "que", "du"},
    "README.de.md": {"der", "die", "das", "und", "für", "mit", "eine", "ist", "von"},
    "README.pt-BR.md": {"o", "a", "os", "as", "para", "com", "uma", "que", "do"},
}
ENGLISH_MARKERS = {"the", "and", "for", "with", "from", "that", "this", "you", "your"}


def _relative_link_errors(path: Path, content: str) -> list[str]:
    errors: list[str] = []
    targets = MARKDOWN_LINK_RE.findall(content) + HTML_LINK_RE.findall(content)
    for target in targets:
        clean = target.split("#", 1)[0]
        if not clean or re.match(r"^[a-z][a-z0-9+.-]*:", clean, re.IGNORECASE):
            continue
        decoded = clean.replace("%20", " ")
        if not (ROOT / decoded).exists():
            errors.append(f"{path.name}: broken relative link {target}")
    return errors


def _table_errors(path: Path, content: str) -> list[str]:
    errors: list[str] = []
    group: list[tuple[int, str]] = []

    def check(rows: list[tuple[int, str]]) -> None:
        if len(rows) < 2:
            return
        counts = [len(re.findall(r"(?<!\\)\|", line)) for _, line in rows]
        if len(set(counts)) != 1:
            errors.append(
                f"{path.name}: inconsistent Markdown table columns "
                f"near line {rows[0][0]} ({counts})"
            )

    for number, line in enumerate(content.splitlines(), 1):
        if line.lstrip().startswith("|"):
            group.append((number, line))
        else:
            check(group)
            group = []
    check(group)
    return errors


def _language_errors(name: str, content: str) -> list[str]:
    errors: list[str] = []
    prose = re.sub(r"```.*?```|<[^>]+>|https?://\S+|`[^`]+`", " ", content, flags=re.DOTALL)
    if name in SCRIPT_REQUIREMENTS:
        count = len(SCRIPT_REQUIREMENTS[name].findall(prose))
        if count < 500:
            errors.append(f"{name}: insufficient target-script prose ({count} characters)")
        paragraphs = re.split(r"\n\s*\n", prose)
        for paragraph in paragraphs:
            ascii_words = re.findall(r"\b[A-Za-z]{3,}\b", paragraph)
            target_chars = SCRIPT_REQUIREMENTS[name].findall(paragraph)
            if len(ascii_words) >= 35 and len(target_chars) < 12:
                errors.append(f"{name}: large unlocalized English paragraph")
                break
    if name in LATIN_MARKERS:
        words = Counter(re.findall(r"\b[a-zà-ÿ]+\b", prose.casefold()))
        target_score = sum(words[word] for word in LATIN_MARKERS[name])
        english_score = sum(words[word] for word in ENGLISH_MARKERS)
        if target_score < max(40, english_score * 2):
            errors.append(
                f"{name}: target-language signal too weak "
                f"(target={target_score}, English={english_score})"
            )
    if name == "README.zh-TW.md":
        traditional = sum(content.count(char) for char in "體與為將標題清單資料軟體說明")
        if traditional < 30:
            errors.append(f"{name}: Traditional Chinese terminology is insufficient")
    if name == "README.ar.md" and not content.lstrip().startswith('<div dir="rtl">'):
        errors.append(f"{name}: main content is not wrapped in an RTL container")
    return errors


def main() -> int:
    errors: list[str] = []
    if not MANIFEST.exists():
        errors.append("missing docs/readme-content-manifest.yml")
    else:
        manifest = MANIFEST.read_text(encoding="utf-8")
        if VERSION not in manifest or LATEST not in manifest:
            errors.append("README content manifest has stale release facts")

    heading_counts: dict[str, int] = {}
    for name, hero in README_HEROES.items():
        path = ROOT / name
        if not path.exists():
            errors.append(f"missing {name}")
            continue
        content = path.read_text(encoding="utf-8")
        headings = HEADING_RE.findall(content)
        heading_counts[name] = len(headings)
        if len(content) < 10_000:
            errors.append(f"{name}: summary-like length ({len(content)} characters)")
        if len(headings) < 45:
            errors.append(f"{name}: too few sections ({len(headings)})")
        normalized = [re.sub(r"\W+", "", title.casefold()) for _, title in headings]
        duplicates = [title for title, count in Counter(normalized).items() if title and count > 1]
        if duplicates:
            errors.append(f"{name}: duplicate headings {duplicates[:3]}")
        if VERSION not in content or LATEST not in content:
            errors.append(f"{name}: missing current release/latest links")
        if RELEASE_TAG and RELEASE not in content:
            errors.append(f"{name}: missing tagged release link")
        if not RELEASE_TAG and RELEASE in content:
            errors.append(f"{name}: candidate README links to an unpublished v3.0.0 release")
        for artifact in ARTIFACTS:
            if artifact not in content:
                errors.append(f"{name}: missing artifact name {artifact}")
        for navigation in NAVIGATION:
            if navigation not in content:
                errors.append(f"{name}: incomplete language navigation ({navigation})")
        for forbidden in FORBIDDEN:
            present = forbidden in content if forbidden == "TODO" else forbidden.casefold() in content.casefold()
            if present:
                errors.append(f"{name}: contains forbidden content {forbidden}")
        if "v1.5.2" in content or "CleanText-Studio-v1.5.2" in content:
            errors.append(f"{name}: contains stale current-version reference")
        if re.search(r"CleanText-Studio-v2\.1\.0-(?:Windows|macOS|Linux|SBOM)", content):
            errors.append(f"{name}: contains stale release asset filename")
        if WINDOWS_PATH_RE.search(content) or "/Users/" in content:
            errors.append(f"{name}: contains a local absolute path")
        if "\ufffd" in content or "□□" in content:
            errors.append(f"{name}: contains replacement/tofu characters")
        if content.count("```") % 2:
            errors.append(f"{name}: unbalanced Markdown code fences")
        for tag in ("div", "p"):
            if len(re.findall(fr"<{tag}\b", content)) != content.count(f"</{tag}>"):
                errors.append(f"{name}: unbalanced <{tag}> tags")
        if not content.endswith("\n") or content.rstrip().endswith("#"):
            errors.append(f"{name}: truncated or malformed file ending")

        images = set(IMAGE_RE.findall(content))
        names = {Path(image).name for image in images}
        if hero not in names:
            errors.append(f"{name}: missing locale hero {hero}")
        missing_shared = REQUIRED_SHARED_IMAGES - names
        if missing_shared:
            errors.append(f"{name}: missing shared screenshots {sorted(missing_shared)}")
        for image in images:
            image_path = ROOT / image
            if not image_path.exists() or image_path.stat().st_size == 0:
                errors.append(f"{name}: missing image {image}")
        errors.extend(_relative_link_errors(path, content))
        errors.extend(_table_errors(path, content))
        errors.extend(_language_errors(name, content))

    if heading_counts:
        spread = max(heading_counts.values()) - min(heading_counts.values())
        if spread > 8:
            errors.append(f"README section parity too uneven: {heading_counts}")
    if errors:
        raise SystemExit("README quality check failed:\n- " + "\n- ".join(errors))
    print(
        f"README quality OK: {len(README_HEROES)} localized pages, "
        f"{min(heading_counts.values())}-{max(heading_counts.values())} sections"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
