from __future__ import annotations

from pathlib import Path

SIDE_CAR = Path(__file__).resolve().parents[2] / "web" / "src-tauri" / "python"


def test_migrates_existing_user_settings_and_model_path(tmp_path, monkeypatch) -> None:
    monkeypatch.syspath_prepend(str(SIDE_CAR))
    from legacy_preferences import legacy_models_directory, legacy_preferences, profile_override

    values = {
        ("", "theme"): "dark",
        ("", "language"): "zh_TW",
        ("updates", "automatic"): "false",
        ("ai", "models_directory"): str(tmp_path),
    }

    def read(group: str, key: str):
        return values.get((group, key))

    assert legacy_preferences(read) == {"theme": "dark", "language": "zh_TW", "automaticUpdates": False}
    assert legacy_models_directory(read) == tmp_path
    assert legacy_preferences(lambda _group, _key: "invalid") == {}
    assert legacy_models_directory(lambda _group, _key: "relative/path") is None
    monkeypatch.setenv("CLEANTEXT_CONFIG_HOME", str(tmp_path))
    assert profile_override("CLEANTEXT_CONFIG_HOME") == tmp_path
    monkeypatch.setenv("CLEANTEXT_CONFIG_HOME", "relative/path")
    assert profile_override("CLEANTEXT_CONFIG_HOME") is None
