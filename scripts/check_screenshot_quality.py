"""Validate current product screenshots and their README references."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageStat

ROOT = Path(__file__).parents[1]
SCREENSHOTS = ROOT / "assets" / "screenshots" / "current"
README_FILES = sorted(ROOT.glob("README*.md"))
MIN_BYTES = 20_000
IMAGE_RE = re.compile(r"assets/screenshots/([^\"')>\s]+\.png)")
# Authentic v3.0.0 workspace captures promoted from the release verification
# artifact (scripts/promote_readme_screenshots.py). Desktop-width views are
# 1440x900; the narrow captures document mobile and Arabic RTL rendering.
EXPECTED_SIZES = {
    "v3-cleanup-light.png": (1440, 900),
    "v3-cleanup-dark.png": (1440, 900),
    "v3-conversion.png": (1440, 900),
    "v3-ai-writing.png": (1440, 900),
    "v3-ai-writing-dark.png": (1440, 900),
    "v3-prompt-studio.png": (1440, 900),
    "v3-model-settings.png": (1440, 900),
    "v3-settings.png": (1440, 900),
    "v3-about.png": (1440, 900),
    "v3-mobile.png": (390, 850),
    "v3-arabic-rtl.png": (390, 844),
}
# Every localized README must show the same core product tour (Phase 5 of the
# v3.0.0 documentation overhaul: equal information across languages).
REQUIRED_REFERENCES = {
    "v3-cleanup-light.png",
    "v3-conversion.png",
    "v3-ai-writing.png",
    "v3-prompt-studio.png",
    "v3-mobile.png",
}


def _metrics(path: Path) -> tuple[int, int, float, float, float]:
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        gray = image.convert("L")
        width, height = gray.size
        gray.thumbnail((320, 180))
        mean, deviation = ImageStat.Stat(gray).mean[0], ImageStat.Stat(gray).stddev[0]
        nonwhite = sum(value < 245 for value in gray.get_flattened_data()) / (
            gray.width * gray.height
        )
    return width, height, mean, deviation, nonwhite


def main() -> int:
    errors: list[str] = []
    found = {path.name for path in SCREENSHOTS.glob("*.png")}
    if missing := EXPECTED_SIZES.keys() - found:
        errors.append(f"missing current screenshots: {sorted(missing)}")
    if unexpected := found - EXPECTED_SIZES.keys():
        errors.append(f"unlisted current screenshots: {sorted(unexpected)}")

    hashes: dict[str, list[str]] = defaultdict(list)
    for name in sorted(EXPECTED_SIZES.keys() & found):
        path = SCREENSHOTS / name
        if path.stat().st_size < MIN_BYTES:
            errors.append(f"{name}: screenshot is too small ({path.stat().st_size} bytes)")
            continue
        try:
            width, height, mean, deviation, nonwhite = _metrics(path)
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: invalid PNG ({exc})")
            continue
        expected_width, expected_height = EXPECTED_SIZES[name]
        if (width, height) != (expected_width, expected_height):
            errors.append(
                f"{name}: expected {expected_width}x{expected_height}, got {width}x{height}"
            )
        if mean < 8 or (mean > 252 and nonwhite < 0.002) or deviation < 2:
            errors.append(f"{name}: screenshot appears blank or solid")
        hashes[hashlib.sha256(path.read_bytes()).hexdigest()].append(name)
    errors.extend(
        f"duplicate screenshot bytes: {names}"
        for names in hashes.values()
        if len(names) > 1
    )

    references: set[str] = set()
    for readme in README_FILES:
        content = readme.read_text(encoding="utf-8")
        for relative in IMAGE_RE.findall(content):
            if not relative.startswith("current/"):
                errors.append(f"{readme.name}: stale screenshot path {relative}")
            references.add(Path(relative).name)
        product_sections = re.findall(
            r"<!-- topic:product -->(.*?)(?=<!-- topic:)",
            content,
            flags=re.DOTALL,
        )
        if len(product_sections) != 1:
            errors.append(f"{readme.name}: expected one product hero section")
        elif "assets/screenshots/current/v3-cleanup-light.png" not in product_sections[0]:
            errors.append(f"{readme.name}: v3.0.0 hero screenshot must appear in product section")
    if unexpected := references - EXPECTED_SIZES.keys():
        errors.append(f"README references unknown screenshots: {sorted(unexpected)}")
    if missing := REQUIRED_REFERENCES - references:
        errors.append(f"missing essential screenshot references: {sorted(missing)}")
    if errors:
        raise SystemExit("Screenshot quality check failed:\n- " + "\n- ".join(errors))
    print(f"Screenshot quality OK: {len(found)} current images, {len(references)} referenced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())