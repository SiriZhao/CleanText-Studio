from PySide6.QtCore import QSettings, Qt

from cleantext_studio.i18n import I18nService


def test_conversion_labels_follow_live_locale_switches(qtbot, tmp_path) -> None:
    settings = QSettings(str(tmp_path / "locale.ini"), QSettings.Format.IniFormat)
    service = I18nService(settings)
    service.set_language("en_US")
    keys = ("conversion.title", "conversion.send_to_ai")
    english = {key: service.tr(key) for key in keys}
    seen = set()

    for language in service.languages():
        if language.code in {"system", "en_US"}:
            continue
        with qtbot.waitSignal(service.language_changed) as change:
            service.set_language(language.code)
        assert change.args == [language.code]
        for key in keys:
            assert service.tr(key) not in {key, english[key]}, (language.code, key)
        expected_direction = (
            Qt.LayoutDirection.RightToLeft
            if language.code == "ar"
            else Qt.LayoutDirection.LeftToRight
        )
        assert service.direction() == expected_direction
        seen.add(language.code)

    assert len(seen) == 11
