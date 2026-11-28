"""Package and smoke-test macOS/Linux PyInstaller outputs for the current release."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]


def _default_platform() -> str:
    system = platform.system().lower()
    return "macos" if system == "darwin" else system


def _version() -> str:
    namespace: dict[str, str] = {}
    exec((ROOT / "src" / "cleantext_studio" / "version.py").read_text(encoding="utf-8"), namespace)
    return namespace["__version__"]


def _package_stage() -> Path:
    path = ROOT / ".tmp" / "posix-package"
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def _copy_legal(stage: Path) -> None:
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_runtime_licenses.py"),
            "--output",
            str(stage),
        ],
        check=True,
        cwd=ROOT,
    )
    shutil.copy2(ROOT / "README.md", stage / "README.md")
    shutil.copy2(ROOT / "LICENSE", stage / "LICENSE")
    python_license = Path(sys.base_prefix) / "LICENSE.txt"
    if python_license.is_file():
        shutil.copy2(python_license, stage / "PYTHON_LICENSE.txt")


def _write_release_metadata(
    release: Path, platform_name: str, version: str, *, local_candidate: bool
) -> None:
    sbom = release / f"CleanText-Studio-v{version}-{platform_name}-SBOM.cdx.json"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_sbom.py"),
            "--requirements",
            str(ROOT / "requirements.lock"),
            "--pyproject",
            str(ROOT / "pyproject.toml"),
            "--target",
            platform_name.split("-", 1)[0].lower(),
            "--version",
            version,
            "--output",
            str(sbom),
        ],
        check=True,
        cwd=ROOT,
    )
    provenance_args = [
        sys.executable,
        str(ROOT / "scripts" / "build_provenance.py"),
        "--target",
        platform_name.split("-", 1)[0].lower(),
        "--version",
        version,
        "--output",
        str(release / f"CleanText-Studio-v{version}-{platform_name}-BUILD_MANIFEST.json"),
    ]
    if local_candidate:
        provenance_args.append("--local-candidate")
    subprocess.run(provenance_args, check=True, cwd=ROOT)


def _smoke_executable(executable: Path) -> None:
    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    process = subprocess.Popen([str(executable)], env=env)
    time.sleep(6)
    if process.poll() is not None:
        raise RuntimeError(f"Packaged executable exited early with code {process.returncode}")
    process.terminate()
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=10)


def package_linux(*, local_candidate: bool = False) -> Path:
    version = _version()
    bundle = ROOT / "dist" / "CleanText Studio"
    if not (bundle / "CleanText Studio").exists():
        raise RuntimeError("Linux PyInstaller bundle is missing")
    subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_runtime_licenses.py"), "--output", str(bundle)],
        check=True,
        cwd=ROOT,
    )
    stage = _package_stage() / f"CleanText-Studio-v{version}-Linux-x86_64"
    shutil.copytree(bundle, stage / "CleanText-Studio")
    _copy_legal(stage)
    launcher = stage / "CleanText-Studio.sh"
    launcher.write_text(
        "#!/usr/bin/env sh\n"
        'cd "$(dirname "$0")"\n'
        'exec "./CleanText-Studio/CleanText Studio" "$@"\n',
        encoding="utf-8",
    )
    launcher.chmod(0o755)
    (stage / "CleanText-Studio" / "CleanText Studio").chmod(0o755)
    release = ROOT / "dist" / "release" / f"v{version}"
    release.mkdir(parents=True, exist_ok=True)
    archive = release / f"CleanText-Studio-v{version}-Linux-x86_64.tar.gz"
    if archive.exists():
        archive.unlink()
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(stage, arcname=stage.name)
    _smoke_executable(bundle / "CleanText Studio")
    _write_release_metadata(
        release, "Linux-x86_64", version, local_candidate=local_candidate
    )
    return archive


def package_macos(*, local_candidate: bool = False) -> Path:
    version = _version()
    app = ROOT / "dist" / "CleanText Studio.app"
    if not (app / "Contents" / "MacOS" / "CleanText Studio").exists():
        raise RuntimeError("macOS .app bundle is missing")
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_runtime_licenses.py"),
            "--output",
            str(app / "Contents" / "Resources"),
        ],
        check=True,
        cwd=ROOT,
    )
    machine = platform.machine().lower()
    arch = "arm64" if machine in {"arm64", "aarch64"} else "x86_64"
    release = ROOT / "dist" / "release" / f"v{version}"
    release.mkdir(parents=True, exist_ok=True)
    platform_name = f"macOS-{arch}"
    stage = _package_stage() / f"CleanText-Studio-v{version}-{platform_name}"
    shutil.copytree(app, stage / "CleanText Studio.app")
    _copy_legal(stage)
    archive = release / f"CleanText-Studio-v{version}-{platform_name}.zip"
    if archive.exists():
        archive.unlink()
    ditto = shutil.which("ditto")
    if ditto is None:
        raise RuntimeError("ditto is required for macOS packaging")
    subprocess.run(
        [ditto, "-c", "-k", "--sequesterRsrc", "--keepParent", str(stage), str(archive)],
        check=True,
    )
    _smoke_executable(app / "Contents" / "MacOS" / "CleanText Studio")
    _write_release_metadata(
        release, platform_name, version, local_candidate=local_candidate
    )
    return archive


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=("linux", "macos"), default=_default_platform())
    parser.add_argument("--local-candidate", action="store_true")
    args = parser.parse_args()
    try:
        artifact = (
            package_linux(local_candidate=args.local_candidate)
            if args.platform == "linux"
            else package_macos(local_candidate=args.local_candidate)
        )
    except Exception as error:
        print(f"Packaging failed: {error}", file=sys.stderr)
        return 1
    print(artifact)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
