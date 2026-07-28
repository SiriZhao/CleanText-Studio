from PySide6.QtCore import QSettings

from cleantext_studio.app import MainWindow
from cleantext_studio.cleaners import clean_text
from cleantext_studio.i18n import I18nService

LOCALES = (
    "zh_CN",
    "en_US",
    "zh_TW",
    "ja_JP",
    "ko_KR",
    "es_ES",
    "fr_FR",
    "de_DE",
    "pt_BR",
    "ru_RU",
    "ar",
    "hi_IN",
)


def test_word_export_structure_summary_counts() -> None:
    blocks = clean_text("## 标题\n\n> 引用\n\n- 列表\n\n|A|B|\n|-|-|\n|1|2|").blocks
    counts = MainWindow._word_structure_counts(blocks)
    assert counts == {
        "structure.headings": 1,
        "structure.lists": 1,
        "structure.tables": 1,
        "structure.quotes": 1,
        "structure.code_blocks": 0,
    }


def test_word_export_summary_is_complete_in_every_locale() -> None:
    settings = QSettings(
        QSettings.Format.IniFormat,
        QSettings.Scope.UserScope,
        "CleanTextStudioTests",
        "word-export-summary",
    )
    settings.clear()
    service = I18nService(settings)
    keys = (
        "dialog.export_failed",
        "dialog.export_summary_intro",
        "dialog.export_summary_recommendation",
        "dialog.export_word_continue",
        "status.export_success",
        "structure.headings",
        "structure.lists",
        "structure.tables",
        "structure.quotes",
        "structure.code_blocks",
    )
    for locale in LOCALES:
        service.set_language(locale)
        for key in keys:
            rendered = service.tr(key, path="C:/safe.docx")
            assert rendered != key
        assert "Word" in service.tr("dialog.export_word_title")
        assert "Word" in service.tr("dialog.export_word_continue")
        assert "{count}" not in service.tr(
            "dialog.export_summary_item",
            count=3,
            item=service.tr("structure.tables"),
        )
        assert "{count}" not in service.tr(
            "dialog.export_summary_residuals",
            count=2,
        )
