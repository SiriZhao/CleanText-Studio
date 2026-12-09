from __future__ import annotations

from PySide6.QtWidgets import QApplication, QMessageBox, QTableWidget

from cleantext_studio.app import MainWindow
from cleantext_studio.system_theme import SystemThemeWatcher
from cleantext_studio.theme import Theme, stylesheet


class MutableThemeReader:
    def __init__(self, current: Theme) -> None:
        self.theme = current

    def current(self) -> Theme:
        return self.theme


def test_system_theme_switch_restyles_open_and_future_dialogs(
    qtbot: object, isolated_main_window_environment: object
) -> None:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    reader = MutableThemeReader(Theme.LIGHT)
    watcher = SystemThemeWatcher(reader)  # type: ignore[arg-type]
    main = MainWindow()
    main.theme_watcher.stop()
    main.theme_watcher = watcher
    watcher.changed.connect(main._system_theme_changed)
    main.theme_preference = Theme.SYSTEM
    qtbot.addWidget(main)  # type: ignore[attr-defined]

    open_dialog = QMessageBox(QMessageBox.Icon.Information, "System", "Open dialog", parent=main)
    qtbot.addWidget(open_dialog)  # type: ignore[attr-defined]
    open_dialog.show()
    main.apply_theme(Theme.SYSTEM)
    QApplication.processEvents()
    light_pixel = open_dialog.grab().toImage().pixelColor(6, 6)
    assert app.styleSheet() == stylesheet(Theme.LIGHT)

    reader.theme = Theme.DARK
    watcher.check()
    QApplication.processEvents()
    dark_pixel = open_dialog.grab().toImage().pixelColor(6, 6)
    assert app.styleSheet() == stylesheet(Theme.DARK)
    assert light_pixel.rgba() != dark_pixel.rgba()

    future_dialog = QMessageBox(QMessageBox.Icon.Information, "System", "Future dialog", parent=main)
    qtbot.addWidget(future_dialog)  # type: ignore[attr-defined]
    future_dialog.show()
    QApplication.processEvents()
    assert future_dialog.grab().toImage().pixelColor(6, 6).rgba() == dark_pixel.rgba()

    reader.theme = Theme.LIGHT
    watcher.check()
    QApplication.processEvents()
    assert app.styleSheet() == stylesheet(Theme.LIGHT)
    assert open_dialog.grab().toImage().pixelColor(6, 6).rgba() == light_pixel.rgba()


def test_existing_table_viewport_does_not_keep_the_previous_theme(qtbot: object) -> None:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    table = QTableWidget(1, 1)
    table.resize(320, 220)
    qtbot.addWidget(table)  # type: ignore[attr-defined]
    table.show()

    app.setStyleSheet(stylesheet(Theme.LIGHT))
    QApplication.processEvents()
    light = table.viewport().grab().toImage().pixelColor(250, 170)
    app.setStyleSheet(stylesheet(Theme.DARK))
    QApplication.processEvents()
    dark = table.viewport().grab().toImage().pixelColor(250, 170)

    assert light.name() == "#ffffff"
    assert dark.name() == "#222b30"
    assert light.rgba() != dark.rgba()


def test_preview_content_paints_the_current_theme_surface(
    qtbot: object, isolated_main_window_environment: object
) -> None:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    main = MainWindow()
    main.theme_watcher.stop()
    qtbot.addWidget(main)  # type: ignore[attr-defined]
    main.show()

    main.apply_theme(Theme.LIGHT)
    QApplication.processEvents()
    light = main.preview_container.grab().toImage().pixelColor(6, 6)
    main.apply_theme(Theme.DARK)
    QApplication.processEvents()
    dark = main.preview_container.grab().toImage().pixelColor(6, 6)

    assert light.name() == "#ffffff"
    assert dark.name() == "#222b30"
