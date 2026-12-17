"""Promote verified workspace captures into the README screenshot set.

The twelve READMEs reference stable assets/screenshots/current/v3-*.png names.
The authoritative captures come from the Playwright workspace suite (npm run
e2e in web/), which renders the shipped React interface in multiple browsers. This
script resizes those verified captures to the README dimensions without
altering content, so the published pages always show the real product.
Historical releases keep their own directories untouched.

Usage:
    python scripts/promote_readme_screenshots.py [SOURCE_DIR]

SOURCE_DIR defaults to web/test-results/screenshots/chromium.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "screenshots" / "current"

# source capture -> (promoted name, target width, target height)
PROMOTIONS: dict[str, tuple[str, int, int]] = {
    "web-cleaner-dark.png": ("v3-cleanup-dark.png", 1440, 900),
    "web-conversion.png": ("v3-conversion.png", 1440, 900),
    "web-ai-writing.png": ("v3-ai-writing.png", 1440, 900),
    "web-ai-writing-dark.png": ("v3-ai-writing-dark.png", 1440, 900),
    "web-prompt-studio.png": ("v3-prompt-studio.png", 1440, 900),
    "web-model-settings-platform.png": ("v3-model-settings.png", 1440, 900),
    "web-settings-light.png": ("v3-settings.png", 1440, 900),
    "web-about.png": ("v3-about.png", 1440, 900),
    "web-arabic-rtl.png": ("v3-arabic-rtl.png", 390, 844),
    "web-cleaner-mobile.png": ("v3-mobile.png", 390, 850),
}

# The hero capture is promoted with the same rules when its source is present,
# so a full re-promotion stays consistent with the rest of the set.
HERO = ("web-cleaner-light.png", "v3-cleanup-light.png", 1440, 900)


def promote(source_dir: Path) -> int:
    if not source_dir.is_dir():
        raise SystemExit(f"Screenshot source directory not found: {source_dir}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    plan = dict(PROMOTIONS)
    plan[HERO[0]] = (HERO[1], HERO[2], HERO[3])
    written = 0
    for name, (target, width, height) in sorted(plan.items()):
        source = source_dir / name
        if not source.is_file():
            print(f"skip {name}: capture missing")
            continue
        with Image.open(source) as image:
            image.load()
            resized = image.convert("RGB").resize((width, height), Image.LANCZOS)
        resized.save(OUTPUT / target, "PNG", optimize=True)
        written += 1
        print(f"promoted {name} -> {target} ({width}x{height})")
    if written == 0:
        raise SystemExit("No captures were promoted.")
    return written


def main() -> int:
    source = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else ROOT / "web" / "test-results" / "screenshots" / "chromium"
    )
    count = promote(source)
    print(f"Promotion complete: {count} screenshots refreshed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
