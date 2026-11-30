"""Version-independent README references follow the maintenance manifests."""

from pathlib import Path

import yaml


def test_readmes_use_version_independent_screenshots_and_current_release() -> None:
    root = Path(__file__).parents[2]
    locales = yaml.safe_load(
        (root / "docs/readme/locales.yml").read_text(encoding="utf-8")
    )["languages"]
    release = yaml.safe_load(
        (root / "docs/readme/release.yml").read_text(encoding="utf-8")
    )
    for locale in locales:
        content = (root / locale["file"]).read_text(encoding="utf-8")
        assert f"assets/screenshots/current/{locale['hero']}" in content
        for other in locales:
            assert f'href="{other["file"]}">{other["label"]}</a>' in content
        assert release["latest_release"] in content
        assert f"({release['tag_release']})" in content
        assert "assets/screenshots/v2.5.5/" not in content
        assert f"**CleanText Studio {release['application_version']}**" in content
    assert release["release_tag"].endswith(f"-r{release['release_revision']}")
    assert len(set(release["assets"].values())) == len(release["assets"])
