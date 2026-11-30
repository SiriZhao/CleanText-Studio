"""Capture the real desktop workspace using the built-in sample and isolated settings."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtCore import QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

from cleantext_studio.about_dialog import AboutDialog
from cleantext_studio.app import MainWindow
from cleantext_studio.converters import ConversionFormat
from cleantext_studio.theme import Theme

LOCALE_SUFFIXES = {
    "zh_CN": "zh-CN", "zh_TW": "zh-TW", "en_US": "en", "ja_JP": "ja",
    "ko_KR": "ko", "es_ES": "es", "fr_FR": "fr", "de_DE": "de",
    "pt_BR": "pt-BR", "ru_RU": "ru", "ar": "ar", "hi_IN": "hi",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--locale", default="en_US")
    parser.add_argument("--main-only", action="store_true")
    parser.add_argument("--all-locales", action="store_true")
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.destination) as settings:
        if os.name == "nt":
            os.environ.setdefault("QT_QPA_PLATFORM", "windows")
        application = QApplication([])
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
        QSettings.setPath(QSettings.Format.IniFormat, QSettings.Scope.UserScope, settings)
        window = MainWindow()
        window.i18n.set_language(args.locale)
        window.resize(1440, 900)
        window.set_theme_preference(Theme.LIGHT)
        window.sidebar_toggle.setChecked(True)
        window.show()
        window.load_sample()
        window.start_clean()
        assert window.worker is not None
        for _ in range(100):
            if window.output.toPlainText():
                break
            QTest.qWait(50)
        assert window.output.toPlainText(), "Cleanup returned no result"

        def capture(name: str, widget: MainWindow | QDialog = window) -> None:
            QTest.qWait(100)
            filename = args.destination / f"{name}.png"
            assert widget.grab().save(str(filename))
            print(f"{name}: {widget.width()} 脳 {widget.height()}, DPR {widget.devicePixelRatioF():g}", flush=True)

        capture("desktop-light")
        if args.all_locales:
            for locale, suffix in LOCALE_SUFFIXES.items():
                window.i18n.set_language(locale)
                capture(f"locale-main-{suffix}")
            window.i18n.set_language(args.locale)
        if args.main_only:
            window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            window.close()
            application.processEvents()
            return
        window.set_theme_preference(Theme.DARK)
        capture("desktop-dark")
        window.sidebar_toggle.click()
        capture("desktop-collapsed")
        window.rules_toggle.click()
        capture("desktop-rules-closed")
        window.sidebar_toggle.click()
        about = AboutDialog(window.i18n, window)
        about.show()
        capture("desktop-about", about)
        about.close()
        window.show_conversion()
        conversion = window.conversion_page
        sample_file = Path(settings) / "workspace-example.md"
        sample_file.write_text(window.input.toPlainText(), encoding="utf-8")
        conversion.load_path(sample_file)
        conversion.target.setCurrentIndex(conversion.target.findData(ConversionFormat.DOCX))
        conversion.convert()
        assert conversion.conversion_result and conversion.conversion_result.tree
        capture("desktop-conversion")
        window.show_settings()
        window.settings_tabs.setCurrentIndex(0)
        capture("desktop-settings-language")
        window.settings_tabs.setCurrentIndex(1)
        capture("desktop-settings-theme")
        window._show_cleanup_workspace()
        window.resize(720, 680)
        capture("desktop-narrow")
        window.sidebar_toggle.click()
        capture("desktop-narrow-navigation")
        window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        window.close()
        application.processEvents()


if __name__ == "__main__":
    main()
