import pytest
from PySide6.QtCore import QSettings

from cleantext_studio import app, system_theme
from cleantext_studio.theme import Theme


@pytest.fixture
def isolated_main_window_environment(monkeypatch, tmp_path):
    settings = QSettings(str(tmp_path / "workspace.ini"), QSettings.Format.IniFormat)
    settings.setValue("updates/automatic", False)
    monkeypatch.setattr(app, "QSettings", lambda *_args, **_kwargs: settings)
    monkeypatch.setattr(
        system_theme.SystemThemeReader, "current", lambda _self: Theme.LIGHT
    )
    return settings
