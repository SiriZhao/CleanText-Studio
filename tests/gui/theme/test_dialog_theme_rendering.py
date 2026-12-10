from __future__ import annotations

from collections import Counter
from collections.abc import Callable

import pytest
from PySide6.QtGui import QColor, QImage
from PySide6.QtWidgets import QApplication, QMessageBox, QWidget

from cleantext_studio.about_dialog import AboutDialog
from cleantext_studio.ai_dialogs import ProviderDialog
from cleantext_studio.app import MainWindow
from cleantext_studio.help_dialog import HelpDialog
from cleantext_studio.theme import DARK, LIGHT, DesignToken, Theme, stylesheet


def _render(widget: QWidget) -> QImage:
    widget.show()
    QApplication.processEvents()
    image = widget.grab().toImage().convertToFormat(QImage.Format.Format_RGBA8888)
    assert not image.isNull()
    return image


def _luminance(color: QColor) -> float:
    return 0.2126 * color.red() + 0.7152 * color.green() + 0.0722 * color.blue()


def _assert_render_contract(image: QImage, token: DesignToken) -> None:
    expected = [QColor(token.background), QColor(token.surface)]
    samples = [
        image.pixelColor(x, y)
        for y in range(0, image.height(), 4)
        for x in range(0, image.width(), 4)
        if image.pixelColor(x, y).alpha() == 255
    ]
    # Windows may composite rounded corners and native frame pixels differently.
    for target in expected:
        matching = sum(
            max(
                abs(color.red() - target.red()),
                abs(color.green() - target.green()),
                abs(color.blue() - target.blue()),
            )
            <= 12
            for color in samples
        )
        assert matching >= max(1, len(samples) // 50)

    luminances = [_luminance(color) for color in samples]
    assert max(luminances) - min(luminances) >= 35


@pytest.mark.parametrize(
    ("theme", "token"),
    [(Theme.LIGHT, LIGHT), (Theme.DARK, DARK)],
)
def test_real_application_dialogs_render_opaque_and_readable(
    qtbot: object,
    theme: Theme,
    token: DesignToken,
    isolated_main_window_environment: object,
) -> None:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    app.setStyleSheet(stylesheet(theme))

    main = MainWindow()
    main.theme_watcher.stop()
    main.apply_theme(theme)
    qtbot.addWidget(main)  # type: ignore[attr-defined]

    factories: list[Callable[[], QWidget]] = [
        lambda: main,
        lambda: AboutDialog(main.i18n, main),
        lambda: HelpDialog(main.i18n, main),
        lambda: ProviderDialog(main),
        lambda: QMessageBox(QMessageBox.Icon.Information, "Export", "Readable text", parent=main),
    ]
    images: list[QImage] = []
    for factory in factories:
        widget = factory()
        if widget is not main:
            qtbot.addWidget(widget)  # type: ignore[attr-defined]
        image = _render(widget)
        _assert_render_contract(image, token)
        images.append(image)
        if widget is not main:
            widget.close()

def test_light_and_dark_dialog_renders_are_visibly_different(qtbot: object) -> None:
    app = QApplication.instance()
    assert isinstance(app, QApplication)
    dialog = QMessageBox(QMessageBox.Icon.Information, "Theme", "Readable text")
    qtbot.addWidget(dialog)  # type: ignore[attr-defined]

    app.setStyleSheet(stylesheet(Theme.LIGHT))
    light = _render(dialog)
    app.setStyleSheet(stylesheet(Theme.DARK))
    QApplication.processEvents()
    dark = _render(dialog)

    light_samples = [
        light.pixelColor(x, y).rgba()
        for y in range(0, light.height(), 4)
        for x in range(0, light.width(), 4)
    ]
    dark_samples = [
        dark.pixelColor(x, y).rgba()
        for y in range(0, dark.height(), 4)
        for x in range(0, dark.width(), 4)
    ]
    light_corner = QColor.fromRgba(Counter(light_samples).most_common(1)[0][0])
    dark_corner = QColor.fromRgba(Counter(dark_samples).most_common(1)[0][0])
    assert _luminance(light_corner) - _luminance(dark_corner) >= 120
    assert light_corner.rgba() != dark_corner.rgba()
