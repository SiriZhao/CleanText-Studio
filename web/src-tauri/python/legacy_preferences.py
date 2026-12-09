"""Read supported preferences from the prior desktop profile without modifying it."""
from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path


def _windows_value(group: str, name: str) -> object:
    if os.name != "nt":
        return None
    import winreg

    root = r"Software\CleanText Studio\CleanText Studio"
    path = root + "\\" + group if group else root
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def legacy_preferences(read: Callable[[str, str], object] = _windows_value) -> dict[str, str | bool]:
    result: dict[str, str | bool] = {}
    theme = read("", "theme")
    if isinstance(theme, str) and theme in ("light", "dark", "system"):
        result["theme"] = theme
    language = read("", "language")
    if isinstance(language, str) and language in {
        "system", "ar", "de_DE", "en_US", "es_ES", "fr_FR", "hi_IN", "ja_JP", "ko_KR",
        "pt_BR", "ru_RU", "zh_CN", "zh_TW",
    }:
        result["language"] = language
    automatic = read("updates", "automatic")
    if isinstance(automatic, (int, str)) and str(automatic).lower() in {"0", "1", "true", "false", "yes", "no"}:
        result["automaticUpdates"] = str(automatic).lower() in {"1", "true", "yes"}
    return result


def legacy_models_directory(read: Callable[[str, str], object] = _windows_value) -> Path | None:
    candidate = read("ai", "models_directory")
    if isinstance(candidate, str) and candidate:
        path = Path(candidate).expanduser()
        if path.is_absolute() and path.is_dir():
            return path
    return None


def profile_override(name: str) -> Path | None:
    value = os.environ.get(name)
    if not value:
        return None
    path = Path(value)
    return path if path.is_absolute() else None
