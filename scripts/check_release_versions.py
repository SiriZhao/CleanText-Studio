"""Verify that maintained application metadata uses one release version."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).parents[1]


def main() -> int:
    version_path = ROOT / "src" / "cleantext_studio" / "version.py"
    match = re.fullmatch(
        r'__version__\s*=\s*["\']([^"\']+)["\']\s*',
        version_path.read_text(encoding="utf-8").strip(),
    )
    if match is None:
        raise SystemExit("Could not parse the Python package version.")
    version = match.group(1)

    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if pyproject["tool"]["hatch"]["version"]["path"] != "src/cleantext_studio/version.py":
        raise SystemExit("Python package metadata no longer uses the checked Python version source.")

    web_package = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))
    web_lock = json.loads((ROOT / "web" / "package-lock.json").read_text(encoding="utf-8"))
    tauri_config = json.loads((ROOT / "web" / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    tauri_manifest = tomllib.loads((ROOT / "web" / "src-tauri" / "Cargo.toml").read_text(encoding="utf-8"))
    cargo_lock = tomllib.loads((ROOT / "web" / "src-tauri" / "Cargo.lock").read_text(encoding="utf-8"))
    checks = [
        ("Web package metadata", web_package["version"]),
        ("Web package lock", web_lock["packages"][""]["version"]),
        ("Tauri bundle metadata", tauri_config["version"]),
        ("Tauri Cargo manifest", tauri_manifest["package"]["version"]),
    ]
    cargo_package = next(
        (package for package in cargo_lock["package"] if package["name"] == tauri_manifest["package"]["name"]),
        None,
    )
    if cargo_package is None:
        raise SystemExit("The application package is missing from Cargo.lock.")
    checks.append(("Tauri Cargo lock", cargo_package["version"]))
    for label, actual in checks:
        if actual != version:
            raise SystemExit(f"{label} is {actual!r}, expected {version!r}.")

    for path in (ROOT / "installer.iss", ROOT / "web" / "src-tauri" / "installer.iss"):
        text = path.read_text(encoding="utf-8")
        installer_version = re.search(r'^\s*#define\s+AppVersion\s+["\']([^"\']+)', text, re.MULTILINE)
        if installer_version is None or installer_version.group(1) != version:
            actual = installer_version.group(1) if installer_version else "missing"
            raise SystemExit(f"Installer version is {actual!r}, expected {version!r} in {path.relative_to(ROOT)}.")

    readmes = sorted(ROOT.glob("README*.md"))
    for readme in readmes:
        text = readme.read_text(encoding="utf-8")
        if f"v{version}" not in text or "releases/latest" not in text:
            raise SystemExit(f"{readme.name} does not advertise v{version} and the current download entry point.")

    for path in (ROOT / "CHANGELOG.md", ROOT / "release-notes.md", ROOT / "docs" / "release" / f"v{version}.en.md"):
        if not path.is_file() or version not in path.read_text(encoding="utf-8"):
            raise SystemExit(f"{path.relative_to(ROOT)} is missing the current release version.")

    print(f"Release version OK: Python, Web, Tauri, Cargo locks, both installers, and {len(readmes)} localized READMEs use {version}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
