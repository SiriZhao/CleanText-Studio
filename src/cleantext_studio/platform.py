"""Small platform boundary for UI, paths, and system integration.

Business code should use these helpers instead of embedding Windows-specific
details. The module intentionally stays small; cross-platform behavior is
verified on real macOS and Linux runners.
"""

from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path

from platformdirs import user_cache_path, user_config_path, user_data_path, user_log_path


def current_platform() -> str:
    system = platform.system().lower()
    if system.startswith("darwin"):
        return "macos"
    if system.startswith("linux"):
        return "linux"
    return "windows"


def is_windows() -> bool:
    return current_platform() == "windows"


def is_macos() -> bool:
    return current_platform() == "macos"


def is_linux() -> bool:
    return current_platform() == "linux"


def resource_path(*parts: str) -> Path:
    """Return a resource path for source runs and PyInstaller bundles."""
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    return root.joinpath(*parts)


def config_dir() -> Path:
    return user_config_path("CleanText Studio")


def cache_dir() -> Path:
    return user_cache_path("CleanText Studio")


def log_dir() -> Path:
    return user_log_path("CleanText Studio")


def data_dir() -> Path:
    return user_data_path("CleanText Studio")


def open_url(url: str) -> bool:
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices

    return QDesktopServices.openUrl(QUrl(url))


def open_path(path: Path) -> bool:
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices

    if QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
        return True
    if is_linux():
        try:
            return subprocess.run(["xdg-open", str(path)], check=False).returncode == 0
        except OSError:
            return False
    return False


def shortcut_sequence(sequence: str) -> str:
    """Translate Ctrl shortcuts to Command on macOS."""
    return sequence.replace("Ctrl+", "Meta+") if is_macos() else sequence


def modifier_name() -> str:
    return "Cmd" if is_macos() else "Ctrl"
