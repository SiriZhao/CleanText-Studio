"""Validate the current product screenshots used by the multilingual READMEs."""

from __future__ import annotations

import struct
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCREENSHOTS = ROOT / "assets" / "screenshots" / "current"
EXPECTED = {
    "v3-about.png",
    "v3-ai-writing-dark.png",
    "v3-ai-writing.png",
    "v3-arabic-rtl.png",
    "v3-cleanup-dark.png",
    "v3-cleanup-light.png",
    "v3-conversion.png",
    "v3-mobile.png",
    "v3-model-settings.png",
    "v3-prompt-studio.png",
    "v3-settings.png",
}
# Narrow device captures (phone viewport) instead of full desktop windows.
TALL_EXCEPTIONS = {"v3-mobile.png", "v3-arabic-rtl.png"}


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        if handle.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("not a PNG")
        handle.read(4)
        if handle.read(4) != b"IHDR":
            raise ValueError("missing PNG header")
        return struct.unpack(">II", handle.read(8))


def main() -> int:
    errors: list[str] = []
    for name in sorted(EXPECTED):
        path = SCREENSHOTS / name
        if not path.exists() or path.stat().st_size < 20_000:
            errors.append(f"missing or too small: {name}")
            continue
        try:
            width, height = png_size(path)
        except ValueError as exc:
            errors.append(f"{name}: {exc}")
            continue
        valid_size = (
            (width >= 300 and height >= 600)
            if name in TALL_EXCEPTIONS
            else (width >= 900 and height >= 500)
        )
        if not valid_size:
            errors.append(f"{name}: insufficient size {width}x{height}")
    found = {path.name for path in SCREENSHOTS.glob("*.png")}
    if unexpected := found - EXPECTED:
        errors.append(f"unlisted current screenshots: {sorted(unexpected)}")
    if errors:
        raise SystemExit("Showcase asset check failed:\n- " + "\n- ".join(errors))
    print(f"Showcase assets OK: {len(EXPECTED)} current PNG files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())