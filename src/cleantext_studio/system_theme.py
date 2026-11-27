from typing import Any, cast

from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication

from .theme import Theme


class SystemThemeReader:
    def current(self) -> Theme:
        app = cast(QGuiApplication | None, QGuiApplication.instance())
        if app is not None:
            scheme = app.styleHints().colorScheme()
            if scheme == Qt.ColorScheme.Dark:
                return Theme.DARK
            if scheme == Qt.ColorScheme.Light:
                return Theme.LIGHT
        try:
            winreg_module = cast(Any, __import__("winreg"))
            key = winreg_module.OpenKey(
                winreg_module.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            value, _ = winreg_module.QueryValueEx(key, "AppsUseLightTheme")
            return Theme.LIGHT if value else Theme.DARK
        except (ModuleNotFoundError, OSError):
            return Theme.LIGHT


class SystemThemeWatcher(QObject):
    changed = Signal(object)

    def __init__(self, reader: SystemThemeReader | None = None, interval_ms: int = 5000) -> None:
        super().__init__()
        self.reader = reader or SystemThemeReader()
        self._current = self.reader.current()
        self.timer = QTimer(self)
        self.timer.setInterval(max(3000, interval_ms))
        self.timer.timeout.connect(self.check)

    def start(self) -> None:
        self.timer.start()

    def stop(self) -> None:
        self.timer.stop()

    def current(self) -> Theme:
        return self._current

    def check(self) -> None:
        current = self.reader.current()
        if current != self._current:
            self._current = current
            self.changed.emit(current)
