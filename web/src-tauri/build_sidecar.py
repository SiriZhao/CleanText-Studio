"""Build the Python engine into a target-specific Tauri sidecar executable."""

from __future__ import annotations

import argparse
import os
import platform
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import PyInstaller.__main__
from docx.parts import hdrftr

ENGINE_ROOT = Path(__file__).resolve().parent
WINDOWS_RUNTIME = "cleantext-engine-runtime"


def target_triple() -> str:
    system = platform.system().casefold()
    machine = platform.machine().casefold()
    if system == "windows" and machine in {"amd64", "x86_64"}:
        return "x86_64-pc-windows-msvc"
    if system == "darwin" and machine in {"arm64", "aarch64"}:
        return "aarch64-apple-darwin"
    if system == "linux" and machine in {"x86_64", "amd64"}:
        return "x86_64-unknown-linux-gnu"
    raise RuntimeError(f"Build sidecars on a supported native runner. Unsupported target: {system}/{machine}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", default=target_triple())
    parser.add_argument("--output", type=Path, default=ENGINE_ROOT / "binaries")
    args = parser.parse_args()

    repository = ENGINE_ROOT.parents[1]
    library = runpy.run_path(str(repository / "scripts" / "build_structure.py"))["build"]()
    subprocess.run([
        sys.executable, str(repository / "scripts" / "build_rust_inventory.py"),
        "--offline", "--engine-only", "--output", str(ENGINE_ROOT / ".tmp" / "licenses"),
    ], check=True)
    bridge = ENGINE_ROOT / "python" / "bridge.py"
    name = f"cleantext-engine-{args.target}"
    args.output.mkdir(parents=True, exist_ok=True)
    windows = sys.platform == "win32"
    distribution = ENGINE_ROOT / ".tmp" / "distribution" if windows else args.output
    build_work = ENGINE_ROOT / ".tmp" / "pyinstaller"
    spec_output = ENGINE_ROOT / ".tmp" / "spec"
    build_work.mkdir(parents=True, exist_ok=True)
    spec_output.mkdir(parents=True, exist_ok=True)

    arguments = [
        str(bridge),
        "--add-binary",
        f"{library}{os.pathsep}cleantext_studio/_native",
        "--add-data",
        f"{ENGINE_ROOT / '.tmp' / 'licenses'}{os.pathsep}licenses/structure",
        # python-docx opens parts/../templates/default-footer.xml. On POSIX
        # parts must exist on disk even when its modules live in the PYZ.
        "--add-data",
        f"{hdrftr.__file__}{os.pathsep}docx/parts",
        "--clean",
        "--noconfirm",
        "--onedir" if windows else "--onefile",
        "--console",
        "--name",
        name,
        "--paths",
        str(repository / "src"),
        "--distpath",
        str(distribution),
        "--workpath",
        str(build_work),
        "--specpath",
        str(spec_output),
    ]
    if windows:
        arguments.extend(["--contents-directory", WINDOWS_RUNTIME])
    arguments.extend(["--exclude-module", "PySide6"])
    PyInstaller.__main__.run(arguments)
    extension = ".exe" if windows else ""
    executable = args.output / f"{name}{extension}"
    if windows:
        # The installer lays the runtime beside the sidecar so every launch can
        # import directly without extracting the same dependencies again.
        source = distribution / name
        shutil.copy2(source / executable.name, executable)
        runtime = source / WINDOWS_RUNTIME
        cargo_root = Path(os.environ.get("CARGO_TARGET_DIR", ENGINE_ROOT / "target"))
        for directory in (args.output, cargo_root / "debug", cargo_root / "release"):
            shutil.copytree(runtime, directory / WINDOWS_RUNTIME, dirs_exist_ok=True)
    if not executable.is_file():
        raise RuntimeError(f"PyInstaller did not produce the sidecar: {executable}")
    print(f"Built {executable} ({executable.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
