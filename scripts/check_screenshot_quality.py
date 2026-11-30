"""Validate the current README screenshots and the retained v2.1.0 archive."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageStat

ROOT = Path(__file__).parents[1]
SCREENSHOTS = ROOT / "assets" / "screenshots" / "v2.1.0"
CURRENT_SCREENSHOTS = ROOT / "assets" / "screenshots" / "v2.5.5"
README_FILES = sorted(ROOT.glob("README*.md"))
MIN_BYTES = 20_000
MIN_WIDTH = 1_600
MIN_HEIGHT = 900
EXPECTED = {
    "01-main-light-en.png",
    "02-main-dark-en.png",
    "03-before-after-en.png",
    "04-table-preview-en.png",
    "05-formula-preview-en.png",
    "06-word-export-en.png",
    "07-settings-en.png",
    "08-ai-config-en.png",
    "09-help-en.png",
    "10-about-en.png",
    "locale-main-en.png",
    "locale-main-zh-CN.png",
    "locale-main-zh-TW.png",
    "locale-main-ja.png",
    "locale-main-ko.png",
    "locale-main-es.png",
    "locale-main-fr.png",
    "locale-main-de.png",
    "locale-main-pt-BR.png",
    "locale-main-ru.png",
    "locale-main-ar.png",
    "locale-main-hi.png",
}
CURRENT_SIZES = {
    **{name: (1440, 900) for name in EXPECTED if name.startswith("locale-main-")},
    "desktop-dark.png": (1440, 900),
    "desktop-collapsed.png": (1440, 900),
    "desktop-about.png": (520, 540),
    "desktop-conversion.png": (1180, 760),
    "desktop-settings-language.png": (1440, 900),
    "desktop-settings-theme.png": (1440, 900),
    "web-light.png": (1440, 900),
    "web-dark.png": (1440, 900),
    "web-collapsed.png": (1440, 900),
    "web-conversion.png": (1440, 900),
    "web-about.png": (1440, 900),
    "web-export.png": (1440, 900),
    "web-mobile.png": (390, 844),
}
IMAGE_RE = re.compile(r"assets/screenshots/([^\"')>\s]+\.png)")


def _image_metrics(path: Path) -> tuple[int, int, float, float, float]:
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        width, height = rgb.size
        sample = rgb.copy()
        sample.thumbnail((320, 180))
        gray = sample.convert("L")
        mean = ImageStat.Stat(gray).mean[0]
        deviation = ImageStat.Stat(gray).stddev[0]
        nonwhite = sum(value < 245 for value in gray.get_flattened_data()) / (
            gray.width * gray.height
        )
    return width, height, mean, deviation, nonwhite


def check_images(
    directory: Path, sizes: dict[str, tuple[int, int]], errors: list[str]
) -> None:
    found = {path.name for path in directory.glob("*.png")}
    if missing := sizes.keys() - found:
        errors.append(f"missing {directory.name} screenshots: {sorted(missing)}")
    if unexpected := found - sizes.keys():
        errors.append(f"unapproved {directory.name} screenshots: {sorted(unexpected)}")

    hashes: dict[str, list[str]] = defaultdict(list)
    for name in sorted(sizes.keys() & found):
        path = directory / name
        if path.stat().st_size < MIN_BYTES:
            errors.append(f"{name}: too small ({path.stat().st_size} bytes)")
        try:
            width, height, mean, deviation, nonwhite = _image_metrics(path)
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: cannot decode PNG ({exc})")
            continue
        min_width, min_height = sizes[name]
        if width < min_width or height < min_height:
            errors.append(f"{name}: insufficient dimensions ({width}x{height})")
        if mean < 8 or (mean > 252 and nonwhite < 0.002) or deviation < 2:
            errors.append(
                f"{name}: suspicious blank/solid image "
                f"(mean={mean:.1f}, deviation={deviation:.1f}, "
                f"nonwhite={nonwhite:.4f})"
            )
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes[digest].append(name)
    for names in hashes.values():
        if len(names) > 1:
            errors.append(f"byte-identical screenshots: {sorted(names)}")


def main() -> int:
    errors: list[str] = []
    check_images(SCREENSHOTS, dict.fromkeys(EXPECTED, (MIN_WIDTH, MIN_HEIGHT)), errors)
    check_images(CURRENT_SCREENSHOTS, CURRENT_SIZES, errors)
    references: set[str] = set()
    for readme in README_FILES:
        text = readme.read_text(encoding="utf-8")
        for relative in IMAGE_RE.findall(text):
            if not relative.startswith(f"{CURRENT_SCREENSHOTS.name}/"):
                errors.append(f"{readme.name}: stale screenshot path {relative}")
            references.add(Path(relative).name)
    if missing_references := references - CURRENT_SIZES.keys():
        errors.append(f"README references unexpected screenshots: {sorted(missing_references)}")
    if unreferenced := CURRENT_SIZES.keys() - references:
        errors.append(f"unreferenced {CURRENT_SCREENSHOTS.name} screenshots: {sorted(unreferenced)}")

    if errors:
        raise SystemExit("Screenshot quality check failed:\n- " + "\n- ".join(errors))
    print(
        f"Screenshot quality OK: {len(EXPECTED) + len(CURRENT_SIZES)} decoded PNG files, "
        f"{len(references)} README-referenced assets"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
