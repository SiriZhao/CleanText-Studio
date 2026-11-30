from PySide6.QtCore import QLocale, QSettings
from PySide6.QtWidgets import QApplication

from cleantext_studio import app
from cleantext_studio.converters import ConversionFormat, ConversionMode
from cleantext_studio.i18n.manager import LANGUAGES, match_locale
from cleantext_studio.theme import Theme


def test_system_locale_uses_ordered_preferences() -> None:
    supported = tuple(language.code for language in LANGUAGES if language.code != "system")
    assert match_locale(["nl-NL", "zh-Hant-HK", "en-GB"], supported) == "zh_TW"
    assert match_locale(["zh-Hans-HK"], supported) == "zh_CN"
    assert match_locale(["pt-PT"], supported) == "pt_BR"
    assert match_locale(["es-MX"], supported) == "es_ES"
    assert match_locale(["nl-NL", "de-AT"], supported) == "de_DE"
    assert match_locale(["unknown"], supported) == "en_US"


def test_workspaces_keep_document_and_persist_preferences(qtbot, monkeypatch, tmp_path) -> None:
    prefs = QSettings(str(tmp_path / "isolated.ini"), QSettings.Format.IniFormat)
    monkeypatch.setattr(app, "QSettings", lambda *_: prefs)
    window = app.MainWindow()
    qtbot.addWidget(window)
    window.show()
    assert window.theme_preference is Theme.SYSTEM
    assert window.i18n.preference == "system"
    system = QLocale.system()
    assert window.i18n.active == match_locale(
        [*system.uiLanguages(), system.name()],
        tuple(language.code for language in LANGUAGES if language.code != "system"),
    )
    window.input.setPlainText("Cleanup is independent")
    existing_windows = {id(widget) for widget in QApplication.topLevelWidgets() if widget.isVisible()}
    window.conversion_action.trigger()
    conversion = window.conversion_page
    assert window.workspace_pages.currentWidget() is conversion
    assert {id(widget) for widget in QApplication.topLevelWidgets() if widget.isVisible()} == existing_windows
    path = tmp_path / "un document.md"
    path.write_text("# Local heading\n\n| A | B |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
    conversion.load_path(path)
    conversion.mode.setCurrentIndex(conversion.mode.findData(ConversionMode.SMART))
    conversion.target.setCurrentIndex(conversion.target.findData(ConversionFormat.MARKDOWN))
    conversion.convert_button.click()
    assert "Local heading" in conversion.result_view.toPlainText()
    result = conversion.conversion_result
    window.navigation_ai_action.trigger()
    window.settings_action.trigger()
    window.language_selector.setCurrentIndex(window.language_selector.findData("zh_CN"))
    window.settings_tabs.setCurrentIndex(1)
    window.theme_selector.setCurrentIndex(window.theme_selector.findData("dark"))
    assert prefs.value("language") == "zh_CN"
    assert prefs.value("theme") == "dark"
    window.conversion_action.trigger()
    assert window.workspace_pages.currentWidget() is conversion
    assert conversion.source_path == path
    assert conversion.conversion_result is result
    assert conversion.mode.currentData() == ConversionMode.SMART
    assert conversion.mode.itemText(0) == "保真转换"
    assert "Local heading" in conversion.preview.toPlainText()
    window.cleanup_action.trigger()
    assert window.input.toPlainText() == "Cleanup is independent"
    window.set_theme_preference(Theme.SYSTEM)
    window.i18n.set_language("system")
    assert prefs.value("language") == "system"
    assert prefs.value("theme") == "system"
