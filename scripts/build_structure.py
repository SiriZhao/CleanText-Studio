"""Build and stage the platform library used by Python and the frozen sidecar."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build() -> Path:
    engine = ROOT / "engine"
    subprocess.run(
        ["cargo", "build", "--release", "--locked", "--target-dir", "target"],
        cwd=engine,
        check=True,
    )
    name = {"win32": "cts_structure.dll", "darwin": "libcts_structure.dylib"}.get(
        sys.platform, "libcts_structure.so"
    )
    binary = engine / "target" / "release" / name
    dest = ROOT / "src" / "cleantext_studio" / "_native" / name
    dest.parent.mkdir(exist_ok=True)
    if not dest.exists() or dest.read_bytes() != binary.read_bytes():
        temp = dest.with_suffix(f".{os.getpid()}.tmp")
        try:
            shutil.copyfile(binary, temp)
            temp.replace(dest)
        finally:
            temp.unlink(missing_ok=True)
    return dest


if __name__ == "__main__":
    print(build())
