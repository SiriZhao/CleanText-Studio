"""Write the version and source identity for a packaged target."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, encoding="utf-8"
    ).strip()


def worktree_is_dirty() -> bool:
    """Return True only when tracked source has uncommitted changes.

    Build steps emit untracked artifacts (dist/, web/dist/, reports/evidence/*.json).
    Those are not source dirt and must not fail formal provenance, so untracked
    files are excluded from the check.
    """
    return bool(git("status", "--porcelain", "--untracked-files=no"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=("windows", "macos", "linux", "web"), required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--local-candidate", action="store_true")
    args = parser.parse_args()
    commit = git("rev-parse", "HEAD")
    dirty = worktree_is_dirty()
    base_tag = f"v{args.version}"
    tag = os.environ.get("CLEANTEXT_RELEASE_TAG", base_tag)
    if not re.fullmatch(rf"{re.escape(base_tag)}(?:-r[1-9][0-9]*)?", tag):
        raise SystemExit("Release tag does not match the software version.")
    if not args.local_candidate:
        tag_exists = bool(git("rev-parse", "-q", "--verify", f"refs/tags/{tag}"))
        tag_type = git("cat-file", "-t", f"refs/tags/{tag}") if tag_exists else "missing"
        if dirty or tag_type != "tag":
            print(f"provenance check failed: dirty={dirty} tag_type={tag_type}", file=sys.stderr)
            if dirty:
                print("modified tracked files:", file=sys.stderr)
                print(git("status", "--porcelain", "--untracked-files=no") or "(none)", file=sys.stderr)
            raise SystemExit("Formal build provenance requires a clean worktree and annotated tag.")
        if git("rev-parse", f"refs/tags/{tag}^{{commit}}") != commit:
            raise SystemExit("The checked-out commit does not match the release tag.")

    lock = "web/package-lock.json" if args.target == "web" else "requirements.lock"
    machine = platform.machine()
    architecture = {"AMD64": "x86_64", "aarch64": "arm64", "ARM64": "arm64"}.get(
        machine, machine.lower()
    )
    output = {
        "version": args.version,
        "commit": commit,
        "tag": None if args.local_candidate else tag,
        "dirty": dirty,
        "local_candidate": args.local_candidate,
        "target": args.target,
        "build_host": platform.system(),
        "architecture": architecture,
        "signing_status": (
            "unsigned_and_notarization_not_configured"
            if args.target == "macos"
            else "unsigned"
            if args.target == "windows"
            else None
        ),
        "built_at_utc": datetime.now(UTC).isoformat(),
        "toolchain": (
            {"node": subprocess.check_output(["node", "--version"], text=True).strip()}
            if args.target == "web"
            else {"python": sys.version.split()[0]}
        ),
        "dependency_lock": {
            "path": lock,
            "sha256": hashlib.sha256((ROOT / lock).read_bytes()).hexdigest(),
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
