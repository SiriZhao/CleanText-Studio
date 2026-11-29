"""Current documentation must identify only the current public release."""

from __future__ import annotations

from pathlib import Path

HEROES = {
    "README.md": "locale-main-en.png",
    "README.zh-CN.md": "locale-main-zh-CN.png",
    "README.zh-TW.md": "locale-main-zh-TW.png",
    "README.ja.md": "locale-main-ja.png",
    "README.ko.md": "locale-main-ko.png",
    "README.es.md": "locale-main-es.png",
    "README.fr.md": "locale-main-fr.png",
    "README.de.md": "locale-main-de.png",
    "README.pt-BR.md": "locale-main-pt-BR.png",
    "README.ru.md": "locale-main-ru.png",
    "README.ar.md": "locale-main-ar.png",
    "README.hi.md": "locale-main-hi.png",
}


def test_readmes_reference_current_release_assets() -> None:
    root = Path(__file__).parents[2]
    for name, hero in HEROES.items():
        path = root / name
        content = path.read_text(encoding="utf-8")
        assert "releases/tag/v2.5.5" in content, path.name
        assert "assets/screenshots/v2.5.5/" in content, path.name
        assert f"assets/screenshots/v2.5.5/{hero}" in content, path.name
        assert "assets/screenshots/v1.5.2/" not in content, path.name
        assert "assets/screenshots/v1.5.0/" not in content, path.name
        assert "assets/screenshots/v1.4" not in content, path.name
