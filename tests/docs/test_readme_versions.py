"""Current documentation must identify only the current public release."""

from __future__ import annotations

import os
from pathlib import Path

HEROES = {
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


def test_readmes_reference_current_release_assets() -> None:
    root = Path(__file__).parents[2]
    release_published = os.environ.get("CLEANTEXT_RELEASE_TAG") == "v3.0.0"
    for name, hero in HEROES.items():
        path = root / name
        content = path.read_text(encoding="utf-8")
        assert "releases/latest" in content, path.name
        assert ("releases/tag/v3.0.0" in content) is release_published, path.name
        assert "assets/screenshots/v3.0.0/" in content, path.name
        assert f"assets/screenshots/v3.0.0/{hero}" in content, path.name
        assert "assets/screenshots/v3.0.0/ai-writing-dark.png" in content, path.name
        assert (root / "assets/screenshots/v3.0.0" / hero).is_file(), path.name
        assert (root / "assets/screenshots/v3.0.0/ai-writing-dark.png").is_file(), path.name
        assert "assets/screenshots/v1.5.2/" not in content, path.name
        assert "assets/screenshots/v1.5.0/" not in content, path.name
        assert "assets/screenshots/v1.4" not in content, path.name
