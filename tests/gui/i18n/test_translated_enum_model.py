from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QComboBox

from cleantext_studio.i18n.service import I18nService
from cleantext_studio.i18n.translated_enum_model import TranslatedEnumItem, TranslatedEnumModel


def test_translated_enum_model_preserves_selected_value(qtbot) -> None:
    service = I18nService(
        QSettings(
            QSettings.Format.IniFormat,
            QSettings.Scope.UserScope,
            "CleanTextTest",
            "EnumModel",
        )
    )
    combo = QComboBox()
    qtbot.addWidget(combo)
    model = TranslatedEnumModel(
        service,
        (
            TranslatedEnumItem("standard", "preset.standard"),
            TranslatedEnumItem("deep", "preset.deep"),
            TranslatedEnumItem("custom", "preset.custom"),
        ),
    )
    model.populate(combo, selected="deep")
    assert combo.currentData() == "deep"
    assert combo.currentText() == service.tr("preset.deep")


def test_translated_enum_model_refreshes_after_language_change(qtbot) -> None:
    service = I18nService(
        QSettings(
            QSettings.Format.IniFormat,
            QSettings.Scope.UserScope,
            "CleanTextTest",
            "EnumModelRefresh",
        )
    )
    combo = QComboBox()
    qtbot.addWidget(combo)
    model = TranslatedEnumModel(
        service,
        (TranslatedEnumItem("standard", "preset.standard"),),
    )
    model.bind(combo)
    service.set_language("en_US")
    assert combo.itemText(0) == "Standard cleaning"
