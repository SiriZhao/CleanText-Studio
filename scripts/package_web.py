"""Assemble the offline Web release archive from a completed Vite build."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def package_web(version: str) -> Path:
    package = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))
    if package["version"] != version:
        raise ValueError("Web package version does not match the requested release")

    source = ROOT / "web" / "dist"
    required = (
        "index.html",
        "LICENSE",
        "THIRD_PARTY_LICENSES.md",
        "THIRD_PARTY_NOTICES.md",
        "SBOM.cdx.json",
        "BUILD_MANIFEST.json",
    )
    missing = [name for name in required if not (source / name).is_file()]
    if missing:
        raise FileNotFoundError(f"Web release is missing required files: {missing}")

    output_dir = ROOT / "dist" / "release" / f"v{version}"
    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / f"CleanText-Studio-v{version}-Web.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED, compresslevel=9) as bundle:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(source).as_posix())

    standalone_files = (
        ("SBOM.cdx.json", f"CleanText-Studio-v{version}-Web-SBOM.cdx.json"),
        ("BUILD_MANIFEST.json", f"CleanText-Studio-v{version}-Web-BUILD_MANIFEST.json"),
    )
    for source_name, output_name in standalone_files:
        (output_dir / output_name).write_bytes((source / source_name).read_bytes())
    return archive


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    print(package_web(args.version))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
