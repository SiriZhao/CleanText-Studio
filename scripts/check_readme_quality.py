"""Offline structural, link, and release-fact checks for localized READMEs."""

from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).parents[1].resolve()
LOCALES = ROOT / "docs" / "readme" / "locales.yml"
RELEASE_CONFIG = ROOT / "docs" / "readme" / "release.yml"
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)|<img\b[^>]*\bsrc=[\"']([^\"']+)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)|<a\b[^>]*\bhref=[\"']([^\"']+)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
TOPICS = (
    "product", "toc", "whats-new", "why", "features", "showcase", "desktop",
    "web", "download", "getting-started", "scenarios", "conversion", "examples",
    "privacy", "architecture", "quality", "faq", "contribute", "developer",
    "limitations", "license",
)
BADGE_PREFIXES = (
    "https://github.com/SiriZhao/CleanText-Studio/actions/",
    "https://img.shields.io/github/",
)
# Every localized page must present the same core product tour.
REQUIRED_SHOTS = (
    "v3-cleanup-light.png",
    "v3-conversion.png",
    "v3-ai-writing.png",
    "v3-prompt-studio.png",
    "v3-mobile.png",
)
ASSET_KEYS = ("windows_setup", "macos_arm64", "linux_x86_64", "web")
README_NAMES = (
    "README.md", "README.zh-CN.md", "README.zh-TW.md", "README.ja.md",
    "README.ko.md", "README.es.md", "README.fr.md", "README.de.md",
    "README.pt-BR.md", "README.ru.md", "README.ar.md", "README.hi.md",
)


def _section(content: str, topic: str) -> str:
    marker = f"<!-- topic:{topic} -->"
    start = content.find(marker)
    if start < 0:
        return ""
    rest = content[start + len(marker) :]
    end = rest.find("<!-- topic:")
    return rest if end < 0 else rest[:end]


def _release_assets() -> dict[str, str]:
    parts = RELEASE_CONFIG.read_text(encoding="utf-8").split("assets:", 1)
    if len(parts) != 2:
        raise ValueError("missing assets block in release.yml")
    return dict(re.findall(r"(?m)^\s+(\w+):\s*(\S.*?)\s*$", parts[1]))


def _download_errors(name: str, destinations: list[str], tag_url: str) -> list[str]:
    """Check download targets independently of the displayed filenames."""
    repository, tag = tag_url.rsplit("/releases/tag/", 1)
    base = f"{repository}/releases/download/"
    expected = {f"{base}{tag}/{asset}" for asset in _release_assets().values()}
    actual = {url for url in destinations if url.startswith(base)}
    errors = []
    if missing := expected - actual:
        errors.append(f"{name}: missing current release links {sorted(missing)}")
    if stale := {url for url in actual if not url.startswith(f"{base}{tag}/")}:
        errors.append(f"{name}: stale release links {sorted(stale)}")
    return errors


def _scalar(path: Path, key: str) -> str:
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
        r"  latest_label: ([^\n]+)\n"
        r"  candidate_label: ([^\n]+)",
        content,
    )
    if tuple(item[0] for item in entries) != README_NAMES:
        raise ValueError("README locale inventory/order differs from the supported locale list")
    return [
        {
            "file": name,
            "label": label,
            "hero": hero,
            "latest_label": latest,
            "candidate_label": candidate,
        }
        for name, label, hero, latest, candidate in entries
    ]


def _destinations(pattern: re.Pattern[str], content: str) -> list[str]:
    return [next(group for group in match.groups() if group) for match in pattern.finditer(content)]


def _body_without_code(content: str) -> str:
    return re.sub(r"(?ms)^```[^\n]*\n.*?^```\s*$", "", content)


def _slug(text: str) -> str:
    text = html.unescape(text).strip().casefold()
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"[*_~]", "", text)
    text = "".join(
        char for char in text
        if char in " -_" or unicodedata.category(char)[0] in {"L", "M", "N"}
    )
    return text.replace(" ", "-").strip("-")


def _heading_slugs(content: str) -> set[str]:
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in content.splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = HEADING_RE.match(line)
        if not heading:
            continue
        base = _slug(heading.group(2))
        count = counts.get(base, 0)
        counts[base] = count + 1
        slugs.add(base if count == 0 else f"{base}-{count}")
    return slugs


def _errors_for(
    name: str,
    expected_hero: str,
    locale_label: str,
    latest_label: str,
    facts: dict[str, str],
) -> list[str]:
    path = ROOT / name
    if not path.is_file():
        return [f"missing {name}"]

    content = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if not content.endswith("\n"):
        errors.append(f"{name}: missing final newline")
    if len(re.findall(r"(?m)^```", content)) % 2:
        errors.append(f"{name}: unbalanced fenced code blocks")
    if "\ufffd" in content or "\u200b" in content:
        errors.append(f"{name}: contains replacement or zero-width characters")
    if re.search(r"(?:\u00c3|\u00c2)[\u0080-\u00bf]|\u00e2\u20ac", content):
        errors.append(f"{name}: contains likely mojibake")
    for tag in ("div", "p"):
        if len(re.findall(fr"<{tag}\b", content, re.IGNORECASE)) != len(
            re.findall(fr"</{tag}\s*>", content, re.IGNORECASE)
        ):
            errors.append(f"{name}: unbalanced <{tag}> tags")

    body = _body_without_code(content)
    headings = [match.group(2) for line in body.splitlines() if (match := HEADING_RE.match(line))]
    if len(content.splitlines()) < 250:
        errors.append(f"{name}: substantive product and contributor guidance is incomplete")
    if len(headings) < 15:
        errors.append(f"{name}: expected at least 15 navigable section headings")
    normalized = [_slug(title) for title in headings]
    if len(normalized) != len(set(normalized)):
        errors.append(f"{name}: duplicate headings")

    destinations = _destinations(LINK_RE, content)
    anchors = _heading_slugs(content)
    for destination in destinations:
        parsed = urlsplit(html.unescape(destination))
        if parsed.scheme or parsed.netloc:
            continue
        raw_path = unquote(parsed.path)
        target_path = (path.parent / raw_path).resolve() if raw_path else path.resolve()
        if not target_path.is_relative_to(ROOT) or not target_path.exists():
            errors.append(f"{name}: broken local link {destination}")
            continue
        if parsed.fragment and target_path.suffix.lower() in {".md", ".html"}:
            target_content = target_path.read_text(encoding="utf-8", errors="replace")
            fragment = unquote(parsed.fragment).casefold()
            target_slugs = _heading_slugs(target_content)
            explicit_ids = set(re.findall(r"""(?i)\bid=["']([^"']+)""", target_content))
            if fragment not in target_slugs and fragment not in explicit_ids:
                errors.append(f"{name}: broken local heading link {destination}")

    for destination in _destinations(LINK_RE, body):
        parsed = urlsplit(html.unescape(destination))
        if not parsed.scheme and not parsed.netloc and not parsed.path and parsed.fragment:
            fragment = unquote(parsed.fragment).casefold()
            if fragment not in anchors:
                errors.append(f"{name}: broken table-of-contents anchor #{fragment}")

    image_targets = _destinations(IMAGE_RE, content)
    for destination in image_targets:
        parsed = urlsplit(html.unescape(destination))
        if parsed.scheme or parsed.netloc:
            if not destination.startswith(BADGE_PREFIXES):
                errors.append(f"{name}: unexpected remote image {destination}")
            continue
        image_path = (path.parent / unquote(parsed.path)).resolve()
        if not image_path.is_relative_to(ROOT) or not image_path.is_file():
            errors.append(f"{name}: missing image {destination}")
        if parsed.path.startswith("assets/screenshots/") and not parsed.path.startswith(
            "assets/screenshots/current/"
        ):
            errors.append(f"{name}: screenshot path is not version independent")

    hero = f"assets/screenshots/current/{expected_hero}"
    if hero not in image_targets:
        errors.append(f"{name}: missing localized hero {hero}")
    if content.count("<!-- topic:product -->") != 1:
        errors.append(f"{name}: expected one product hero marker")
    if content.count("<!-- release:begin -->") != 1 or content.count("<!-- release:end -->") != 1:
        errors.append(f"{name}: expected one bounded release-facts block")

    latest = facts["latest_release"]
    tag_url = facts["tag_release"]
    if f"[{latest_label}]({latest})" not in content:
        errors.append(f"{name}: missing localized latest-release link")
    if facts["release_status"] == "candidate":
        candidate = next(item["candidate_label"] for item in _languages() if item["file"] == name)
        if f"**CleanText Studio v{facts['application_version']} {candidate}**" not in content:
            errors.append(f"{name}: missing unreleased candidate status")
        if f"/releases/tag/v{facts['application_version']}" in content:
            errors.append(f"{name}: links to an unpublished v{facts['application_version']} tag")
    else:
        errors.extend(_download_errors(name, destinations, tag_url))
        if not re.search(rf"\[{re.escape(facts['release_tag'])}\]\({re.escape(tag_url)}\)", content):
            errors.append(f"{name}: missing current release-tag link")
        if f"**CleanText Studio {facts['application_version']}**" not in content:
            errors.append(f"{name}: incorrect application version")
    if facts["application_version"] not in content:
        errors.append(f"{name}: incorrect application version")
    if any(marker in content for marker in ("v1.5.2", "v2.1.0", "v2.5.0")):
        errors.append(f"{name}: contains historical release narrative")
    if re.search(r"\b(?:seamless|revolutionary|game-changing|ultimate)\b", content, re.IGNORECASE):
        errors.append(f"{name}: contains unsupported generic marketing language")
    if re.search(r"\b(?:coming soon|roadmap|planned feature)\b", content, re.IGNORECASE):
        errors.append(f"{name}: may imply an unverified roadmap commitment")

    required_files = set(README_NAMES)
    language_links = {
        Path(urlsplit(destination).path).name
        for destination in destinations
        if not urlsplit(destination).scheme and Path(urlsplit(destination).path).name.startswith("README")
    }
    if missing := required_files - language_links:
        errors.append(f"{name}: missing language links {sorted(missing)}")
    for locale in _languages():
        if f'href="{locale["file"]}">{locale["label"]}</a>' not in content:
            errors.append(f"{name}: incorrect language label for {locale['file']}")

    if name == "README.ar.md" and not content.lstrip().startswith('<div dir="rtl">'):
        errors.append(f"{name}: Arabic body must declare RTL direction")
    for topic in TOPICS:
        if f"<!-- topic:{topic} -->" not in content:
            errors.append(f"{name}: missing required section marker {topic}")
    for required in (
        "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md", "THIRD_PARTY_LICENSES.md",
    ):
        if required not in content:
            errors.append(f"{name}: missing project-governance link {required}")

    lower = content.casefold()
    for fact, present in (
        ("20 MiB browser limit", re.search(rf'{facts["web_file_limit_mib"]}\s*(?:mi?b|mio|м(?:и)?б|م)', lower)),
        ("DOCX support boundary", "docx" in lower),
        ("legacy DOC boundary", ".doc" in lower),
        ("privacy boundary", any(word in lower for word in ("privacy", "privacidad", "confidential", "gopaniya", "الخصوص", "プライバシー", "개인정보", "隱私", "隐私", "приват"))),
    ):
        if not present:
            errors.append(f"{name}: missing core product fact: {fact}")
    errors.extend(_stale_content_errors(name, content, facts))
    return errors


def _stale_content_errors(name: str, content: str, facts: dict[str, str]) -> list[str]:
    """Detect v2-era leftovers that structural checks alone cannot see."""
    errors: list[str] = []
    candidate = next(item["candidate_label"] for item in _languages() if item["file"] == name)
    if facts["release_status"] == "stable":
        prose = re.sub(
            r"(?ms)^<!-- release:begin -->.*?^<!-- release:end -->\s*$", "", content
        )
        prose = _body_without_code(prose)
        if candidate.casefold() in prose.casefold():
            errors.append(f"{name}: stable release keeps candidate wording {candidate!r}")

    features = _section(content, "features")
    if len(re.findall(r"(?m)^### ", features)) < 5:
        errors.append(f"{name}: core workspaces need at least five labelled subsections")
    for module in ("AI Writing", "Prompt Studio"):
        if content.count(module) < 2:
            errors.append(f"{name}: {module} needs repeated coverage across sections")

    matrix = _section(content, "desktop") + _section(content, "web")
    if len(re.findall(r"(?m)^\s*\|.*\|\s*$", matrix)) < 12:
        errors.append(f"{name}: desktop/web capability matrix looks incomplete")

    developer = _section(content, "developer")
    if "npm run tauri:dev" not in developer:
        errors.append(f"{name}: developer section lacks the Tauri desktop entry")
    for line in content.splitlines():
        if "cleantext_studio.main" in line and "PySide6" not in line:
            errors.append(f"{name}: legacy PySide6 entry must stay labelled as legacy")

    referenced = set(re.findall(r"assets/screenshots/current/([\w.-]+\.png)", content))
    if len(referenced) < 5:
        errors.append(f"{name}: README shows fewer than five product screenshots")
    if missing_shots := set(REQUIRED_SHOTS) - referenced:
        errors.append(f"{name}: missing core screenshot coverage {sorted(missing_shots)}")

    assets = _release_assets()
    if missing_assets := [
        assets[k] for k in ASSET_KEYS if k in assets and assets[k] not in content
    ]:
        errors.append(f"{name}: missing current release asset names {sorted(missing_assets)}")
    return errors


def main() -> int:
    languages = _languages()
    discovered = {item.name for item in ROOT.glob("README*.md")}
    if discovered != set(README_NAMES):
        raise SystemExit(
            f"README inventory mismatch: expected {sorted(README_NAMES)}, found {sorted(discovered)}"
        )
    facts = {
        key: _scalar(RELEASE_CONFIG, key)
        for key in ("latest_release", "tag_release", "application_version", "release_tag", "release_status", "web_file_limit_mib")
    }
    errors = [
        error
        for locale in languages
        for error in _errors_for(
            locale["file"], locale["hero"], locale["label"], locale["latest_label"], facts
        )
    ]
    if errors:
        raise SystemExit("README quality check failed:\n- " + "\n- ".join(errors))
    print(f"README quality OK: {len(languages)} localized pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
