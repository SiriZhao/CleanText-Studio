"""Inventory Cargo's locked graphs and ship the engine crates' upstream notices.

Run with --offline after fetching dependencies. The host graph includes all
platforms. Neither graph is an assertion that every crate contributed code to
the final binary. The lock SHA-256 hashes the actual checkout bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LICENSES = "RUST_ENGINE_LICENSES.txt"
INVENTORY = "RUST_DEPENDENCIES.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def notices(package: dict[str, Any], bundle: bytearray) -> dict[str, str]:
    """Collect all license alternatives and supplementary terms, including Unicode."""
    directory = Path(package["manifest_path"]).parent
    files = {
        path for path in directory.iterdir()
        if path.is_file() and path.name.lower().startswith(
            ("license", "licence", "unlicense", "notice", "copying")
        )
    }
    if package["license_file"]:
        files.add(directory / package["license_file"])
    label = f"{package['name']} {package['version']}"
    if not files:
        raise ValueError(f"Missing upstream license text for {label}")
    hashes = {}
    for path in sorted(files, key=lambda path: path.name):
        if not path.resolve().is_relative_to(directory.resolve()):
            raise ValueError(f"License file outside crate directory for {label}")
        payload = path.read_bytes()
        if not payload.decode("utf-8").strip():
            raise ValueError(f"Empty license file for {label}: {path.name}")
        hashes[path.name] = digest(payload)
        bundle.extend(f"\n===== {label} / {path.name} =====\n\n".encode())
        bundle.extend(payload)
        bundle.extend(b"\n")
    return hashes


def inventory(
    directory: Path, *, offline: bool, bundle: bytearray | None = None,
    target: str | None = None,
) -> dict[str, Any]:
    lock = directory / "Cargo.lock"
    raw = lock.read_bytes()
    checksums = {
        (p["name"], p["version"], p.get("source")): p.get("checksum")
        for p in tomllib.loads(raw.decode())["package"]
    }
    args = ["cargo", "metadata", "--format-version", "1", "--locked"]
    if offline:
        args.append("--offline")
    if target:
        args.extend(["--filter-platform", target])
    metadata = json.loads(subprocess.check_output(args, cwd=directory))
    if lock.read_bytes() != raw:
        raise RuntimeError("Cargo.lock changed during inventory generation")
    packages = {p["id"]: p for p in metadata["packages"]}
    nodes = {n["id"]: n for n in metadata["resolve"]["nodes"]}
    root = metadata["resolve"]["root"]
    # Resolve normal dependencies transitively. Proc macros and build-only
    # dependencies execute on the build host and are still included in notices.
    normal = set()
    pending = [root]
    while pending:
        key = pending.pop()
        if key in normal or any("proc-macro" in t["kind"] for t in packages[key]["targets"]):
            continue
        normal.add(key)
        pending.extend(
            dep["pkg"] for dep in nodes[key]["deps"]
            if any(kind["kind"] is None for kind in dep["dep_kinds"])
        )

    def label(key: str) -> str:
        return f"{packages[key]['name']}@{packages[key]['version']}"

    if len({label(key) for key in nodes}) != len(nodes):
        raise ValueError("Ambiguous crate identifiers across different Cargo sources")
    records = []
    for key in sorted(nodes.keys() - {root}, key=label):
        package = packages[key]
        identity = (package["name"], package["version"], package["source"])
        checksum = checksums[identity]
        if not checksum or not package["source"].startswith("registry+"):
            raise ValueError(f"Expected checksummed registry crate: {label(key)}")
        record = {
            "id": label(key),
            "source": package["source"],
            "sha256": checksum,
            "license": package["license"] or "NOASSERTION",
            "scope": "normal" if key in normal else "build-or-dev",
            "direct": key in nodes[root]["dependencies"],
            "dependencies": sorted(map(label, nodes[key]["dependencies"])),
        }
        if bundle is not None:
            record["licenseFiles"] = notices(package, bundle)
        records.append(record)
    return {
        "root": label(root),
        "target": target or "all",
        "lockfile": lock.relative_to(ROOT).as_posix(),
        "lockfileSha256": digest(raw),
        "packages": records,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--engine-only", action="store_true")
    args = parser.parse_args()
    bundle = bytearray(b"CleanText Studio structure engine - upstream Cargo notices\n")
    graphs = {"engine": inventory(
        ROOT / "engine", offline=args.offline, bundle=bundle, target="wasm32-unknown-unknown"
    )}
    if not args.engine_only:
        graphs["desktop"] = inventory(ROOT / "web/src-tauri", offline=args.offline)
    report = {
        "schemaVersion": 1,
        "graphs": graphs,
        "engineNotices": {"file": LICENSES, "sha256": digest(bytes(bundle))},
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / LICENSES).write_bytes(bundle)
    (args.output / INVENTORY).write_bytes((json.dumps(report, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({name: len(graph["packages"]) for name, graph in graphs.items()}))


if __name__ == "__main__":
    main()
