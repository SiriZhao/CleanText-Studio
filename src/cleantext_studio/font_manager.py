from PySide6.QtGui import QFont, QFontDatabase

from cleantext_studio.platform import is_macos


class FontManager:
    def __init__(self, families: set[str] | None = None, locale: str = "en_US") -> None:
        self.families = families if families is not None else set(QFontDatabase.families())
        self.locale = locale

    def ui_family(self) -> str:
        locale_candidates = {
            "zh_CN": [
                "PingFang SC",
                "Noto Sans CJK SC",
                "Noto Sans SC",
                "Microsoft YaHei UI",
                "Microsoft YaHei",
            ],
            "zh_TW": [
                "PingFang TC",
                "Noto Sans CJK TC",
                "Microsoft JhengHei UI",
                "Microsoft JhengHei",
            ],
            "ja_JP": ["Hiragino Sans", "Noto Sans CJK JP", "Yu Gothic UI", "Meiryo UI"],
            "ko_KR": ["Apple SD Gothic Neo", "Noto Sans CJK KR", "Malgun Gothic"],
            "ar": ["Geeza Pro", "Noto Sans Arabic", "Segoe UI", "Arial"],
            "hi_IN": ["Noto Sans Devanagari", "Nirmala UI", "Segoe UI"],
        }
        candidates = locale_candidates.get(
            self.locale,
            (
                ["SF Pro Text", "Helvetica Neue", "Microsoft YaHei UI", "Segoe UI"]
                if is_macos()
                else ["Noto Sans", "Ubuntu", "DejaVu Sans", "Microsoft YaHei UI", "Segoe UI"]
            ),
        )
        return next(
            (name for name in candidates if name in self.families),
            QFont().defaultFamily() or "Sans Serif",
        )

    def editor_family(self) -> str:
        return self.ui_family()

    def code_family(self) -> str:
        return next(
            (
                name
                for name in [
                    "Cascadia Mono",
                    "Consolas",
                    "Menlo",
                    "JetBrains Mono",
                    "Noto Sans Mono",
                    "Ubuntu Mono",
                    "DejaVu Sans Mono",
                ]
                if name in self.families
            ),
            QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont).family(),
        )

    def application_font(self) -> QFont:
        font = QFont(self.ui_family())
        font.setPixelSize(14)
        return font
