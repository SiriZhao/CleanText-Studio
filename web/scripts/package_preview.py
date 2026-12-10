"""Package the internal Web candidate from a completed local build."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web"
OUTPUT = ROOT / "dist" / "candidates"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def package(dest: Path, binaries: dict[str, bytes], target: str, build: dict, source_ref: str | None) -> None:
    files = binaries | {
        "BUILD_MANIFEST.json": (
            json.dumps(
                {
                    "scope": "internal-preview",
                    "target": target,
                    "version": build["version"],
                    "buildId": build["buildId"],
                    "sourceCommit": source_ref,
                    "signed": False,
                },
                indent=2,
            ) + "\n"
        ).encode(),
    }
    checksums = "".join(f"{digest(data)}  {name}\n" for name, data in sorted(files.items())).encode()
    with ZipFile(dest, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for name, data in sorted((files | {"SHA256SUMS.txt": checksums}).items()):
            archive.writestr(name, data)
    with ZipFile(dest) as archive:
        if archive.testzip() is not None or any(digest(archive.read(name)) != digest(data) for name, data in files.items()):
            raise RuntimeError(f"Archive verification failed: {dest.name}")
    print(f"{digest(dest.read_bytes())}  {dest.name}  ({dest.stat().st_size:,} bytes)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-ref", help="Commit containing the source used for these builds")
    args = parser.parse_args()
    browser = WEB / "dist"
    web_build = json.loads((browser / "version.json").read_text(encoding="utf-8"))
    version = web_build["version"]
    if "preview" not in version:
        raise RuntimeError("This script accepts internal preview builds")
    output = OUTPUT / f"v{version}"
    output.mkdir(parents=True, exist_ok=True)
    web_files = {path.relative_to(browser).as_posix(): path.read_bytes() for path in browser.rglob("*") if path.is_file()}
    package(output / f"CleanText-Studio-v{version}-Web.zip", web_files, "web", web_build, args.source_ref)


if __name__ == "__main__":
    main()
