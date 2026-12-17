"""Regression gates for the stale-content classes found in the v3.0.0 audit.

Each test feeds the README quality gate content shaped like the old pages and
asserts the specific problem is detected, so the mistakes of the 2.5.x-era
documentation (candidate wording after a stable release, compressed AI
Writing/Prompt Studio coverage, thin Desktop/Web matrices, legacy PySide6
developer entries, stale screenshots and stale asset names) cannot return.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_readme_quality as gate  # noqa: E402

FACTS = {"release_status": "stable"}

RELEASE_BLOCK = (
    "<!-- release:begin -->\n"
    "**CleanText Studio 3.0.0** · [v3.0.0](https://github.com/SiriZhao/"
    "CleanText-Studio/releases/tag/v3.0.0) · [Latest release](https://github.com/"
    "SiriZhao/CleanText-Studio/releases/latest)\n"
    "<!-- release:end -->"
)

RELEASE_ASSETS = gate._release_assets()
ASSETS = tuple(RELEASE_ASSETS[key] for key in gate.ASSET_KEYS)

SHOTS = "\n".join(
    f"![shot {i}](assets/screenshots/current/{name})"
    for i, name in enumerate(
        (
            "v3-cleanup-light.png",
            "v3-conversion.png",
            "v3-ai-writing.png",
            "v3-prompt-studio.png",
            "v3-mobile.png",
        )
    )
)

MATRIX = "\n".join(
    f"| capability {i} | yes | yes |" for i in range(14)
)

VALID = f"""{RELEASE_BLOCK}

<!-- topic:product -->
{SHOTS}
AI Writing and Prompt Studio are covered here.

<!-- topic:features -->
### Text cleanup
### File conversion
### AI Writing with diff review
### Prompt Studio workbench
### Settings and model management
Prompt Studio templates and AI Writing tools both work here.

<!-- topic:desktop -->
{MATRIX}

<!-- topic:developer -->
```sh
npm run tauri:dev
```

<!-- topic:download -->
{' '.join(ASSETS)}
"""


def _errors(content: str) -> list[str]:
    return gate._stale_content_errors("README.md", content, FACTS)


def test_current_english_readme_has_no_stale_content_flags() -> None:
    content = (ROOT / "README.md").read_text(encoding="utf-8")
    assert _errors(content) == []


def test_candidate_wording_outside_release_block_is_flagged() -> None:
    content = VALID + "\nThe workspace shell is still a candidate release of 3.0.0.\n"
    assert any("candidate wording" in error for error in _errors(content))


def test_candidate_wording_inside_release_block_is_allowed() -> None:
    assert not any("candidate wording" in error for error in _errors(VALID))


def test_compressed_workspace_sections_are_flagged() -> None:
    content = VALID.replace("<!-- topic:features -->", "<!-- topic:features -->")
    content = content.replace("### AI Writing with diff review\n", "")
    content = content.replace("### Prompt Studio workbench\n", "")
    assert any("five labelled subsections" in error for error in _errors(content))


def test_single_mention_ai_modules_are_flagged() -> None:
    stripped = VALID.replace("AI Writing and Prompt Studio are covered here.", "").replace(
        "Prompt Studio templates and AI Writing tools both work here.", ""
    )
    errors = _errors(stripped)
    assert any("AI Writing needs repeated coverage" in error for error in errors)
    assert any("Prompt Studio needs repeated coverage" in error for error in errors)


def test_thin_desktop_web_matrix_is_flagged() -> None:
    content = VALID.replace(MATRIX, "| capability | yes |\n| export | yes |")
    assert any("capability matrix" in error for error in _errors(content))


def test_unlabelled_legacy_pyside6_entry_is_flagged() -> None:
    content = VALID + "\n```sh\npython -m cleantext_studio.main\n```\n"
    assert any("legacy PySide6" in error for error in _errors(content))


def test_missing_release_asset_names_is_flagged() -> None:
    assert not any("release asset names" in error for error in _errors(VALID))
    content = VALID.replace(ASSETS[0], "old-portable-package.zip")
    assert any("release asset names" in error for error in _errors(content))


def test_current_filenames_do_not_hide_old_or_missing_download_urls() -> None:
    tag_url = gate._scalar(gate.RELEASE_CONFIG, "tag_release")
    base = tag_url.replace("/releases/tag/", "/releases/download/")
    urls = [f"{base}/{asset}" for asset in RELEASE_ASSETS.values()]
    assert gate._download_errors("README.md", urls, tag_url) == []
    urls[0] = f"{base.rsplit('/', 1)[0]}/v0.0.1/{ASSETS[0]}"
    errors = gate._download_errors("README.md", urls, tag_url)
    assert any("missing current release links" in error for error in errors)
    assert any("stale release links" in error for error in errors)


def test_browser_guide_links_to_the_published_web_archive() -> None:
    if gate._scalar(gate.RELEASE_CONFIG, "release_status") == "stable":
        guide = (ROOT / "web" / "README.md").read_text(encoding="utf-8")
        tag_url = gate._scalar(gate.RELEASE_CONFIG, "tag_release")
        base = tag_url.replace("/releases/tag/", "/releases/download/")
        assert f"{base}/{RELEASE_ASSETS['web']}" in gate._destinations(gate.LINK_RE, guide)


def test_missing_core_screenshots_is_flagged() -> None:
    content = VALID.replace("assets/screenshots/current/v3-prompt-studio.png",
                            "assets/screenshots/current/v3-about.png").replace(
        "assets/screenshots/current/v3-ai-writing.png",
        "assets/screenshots/current/v3-cleanup-dark.png")
    assert any("screenshot coverage" in error for error in _errors(content))


def test_slug_matches_github_anchor_algorithm() -> None:
    assert gate._slug("Download & Install") == "download--install"
    assert gate._slug("Quality & Engineering") == "quality--engineering"
    assert gate._slug("What's new in v3.0.0") == "whats-new-in-v300"
