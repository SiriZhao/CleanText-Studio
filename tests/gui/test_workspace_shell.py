from PySide6.QtCore import Qt

from cleantext_studio.app import MainWindow


def test_narrow_sidebar_and_inspector_overlay_keep_document_width(
    qtbot, isolated_main_window_environment
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.resize(720, 680)
    window.show()
    window.input.setPlainText("Independent document state")
    assert window.sidebar_compact
    assert not window.sidebar_toggle.isChecked()
    width = window.source_card.width()
    window.sidebar_toggle.click()
    assert window.sidebar_toggle.isChecked()
    assert window.source_card.width() == width
    qtbot.keyClick(window, Qt.Key.Key_Escape)
    assert not window.sidebar_toggle.isChecked()
    window.rules_toggle.click()
    assert window.settings_panel.isVisible()
    assert window.rules_overlay_on
    assert window.source_card.width() == width
    window.resize(1280, 720)
    assert window.splitter.count() == 3
    assert window.input.toPlainText() == "Independent document state"


def test_language_switch_keeps_options_and_translates_chrome(
    qtbot, isolated_main_window_environment
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    previous = window.i18n.preference
    try:
        window.input.setPlainText("Unmodified source")
        window.preset.setCurrentIndex(window.preset.findData("deep"))
        assert window.preset.currentData() == "deep"
        window.i18n.set_language("zh_CN")
        assert window.rules_toggle.text() == "规则"
        assert window.result_notice.text() == "尚未清洗"
        window.i18n.set_language("ar")
        assert window.layoutDirection() == Qt.LayoutDirection.RightToLeft
        assert window.rules_toggle.text() == "القواعد"
        assert window.preset.currentData() == "deep"
        assert window.input.toPlainText() == "Unmodified source"
    finally:
        window.i18n.set_language(previous)
