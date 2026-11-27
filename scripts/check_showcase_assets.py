"""Validate the formal v2.1.0 showcase assets used by every README."""

from __future__ import annotations

import struct
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCREENSHOTS = ROOT / "assets" / "screenshots" / "v2.1.0"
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
    "locale-main-ar.png",
    "locale-main-de.png",
    "locale-main-en.png",
    "locale-main-es.png",
    "locale-main-fr.png",
    "locale-main-hi.png",
    "locale-main-ja.png",
    "locale-main-ko.png",
    "locale-main-pt-BR.png",
    "locale-main-ru.png",
    "locale-main-zh-CN.png",
    "locale-main-zh-TW.png",
}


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
        # The settings asset is an intentional tall panel crop; every other
        # capture is a full 1600×960 window.
        valid_size = width >= 900 and height >= 500
        if not valid_size:
            errors.append(f"{name}: insufficient size {width}x{height}")
    if errors:
        raise SystemExit("Showcase asset check failed:\n- " + "\n- ".join(errors))
    print(f"Showcase assets OK: {len(EXPECTED)} v2.1.0 PNG files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
