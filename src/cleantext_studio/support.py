"""Voluntary, configuration-driven support options for CleanText Studio."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from cleantext_studio.i18n import I18nService
from cleantext_studio.platform import resource_path


@dataclass(frozen=True, slots=True)
class SupportOptions:
    github_star: str
    wechat_pay: Path | None
    alipay: Path | None
    github_sponsors: str | None
    ko_fi: str | None
    buy_me_a_coffee: str | None


def _safe_https(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.netloc:
        return None
    return value


def load_support_options(config_path: Path | None = None) -> SupportOptions:
    path = config_path or resource_path("assets", "sponsors", "config.json")
    data = json.loads(path.read_text(encoding="utf-8"))

    def image(name: object) -> Path | None:
        if not isinstance(name, str) or Path(name).name != name:
            return None
        candidate = path.parent / name
        return candidate if candidate.is_file() else None

    return SupportOptions(
        github_star=_safe_https(data.get("github_star")) or "",
        wechat_pay=image(data.get("wechat_pay")),
        alipay=image(data.get("alipay")),
        github_sponsors=_safe_https(data.get("github_sponsors")),
        ko_fi=_safe_https(data.get("ko_fi")),
        buy_me_a_coffee=_safe_https(data.get("buy_me_a_coffee")),
    )


class SupportPopover(QDialog):
    """Compact popup with only the payment methods configured by the developer."""

    def __init__(
        self,
        service: I18nService,
        parent: QWidget | None = None,
        options: SupportOptions | None = None,
    ) -> None:
        super().__init__(parent, Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.service = service
        self.options = options or load_support_options()
        self.setObjectName("supportPopover")
        self.setMinimumWidth(390)
        self.setMaximumWidth(560)
        self.setAccessibleName(service.tr("sponsor.title"))
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        panel = QFrame()
        panel.setObjectName("cardPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(QPixmap(str(resource_path("assets", "icon.png"))).scaled(
            QSize(34, 34), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        ))
        logo.setAccessibleName(service.tr("app.title"))
        brand.addWidget(logo)
        self.title = QLabel()
        self.title.setObjectName("panelTitle")
        self.title.setStyleSheet("font-size: 17px; font-weight: 650;")
        brand.addWidget(self.title, 1)
        layout.addLayout(brand)

        self.message = QLabel()
        self.message.setWordWrap(True)
        self.message.setObjectName("muted")
        layout.addWidget(self.message)

        self.payment_row = QHBoxLayout()
        self.payment_row.setSpacing(10)
        self.payment_cards: list[tuple[QLabel, str]] = []
        for image_path, key in (
            (self.options.wechat_pay, "sponsor.wechat"),
            (self.options.alipay, "sponsor.alipay"),
        ):
            if image_path is None:
                continue
            card = QFrame()
            card.setObjectName("supportMethod")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)
            card_layout.setSpacing(6)
            image = QLabel()
            pixmap = QPixmap(str(image_path))
            if pixmap.isNull():
                continue
            image.setPixmap(pixmap.scaled(
                QSize(185, 245),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
            image.setAlignment(Qt.AlignmentFlag.AlignCenter)
            image.setAccessibleName(service.tr(key))
            card_layout.addWidget(image)
            label = QLabel()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(label)
            self.payment_cards.append((label, key))
            self.payment_row.addWidget(card)
        if self.payment_cards:
            layout.addLayout(self.payment_row)

        self.links = QHBoxLayout()
        self.star_button = QPushButton()
        self.star_button.clicked.connect(lambda: self._open(self.options.github_star))
        self.links.addWidget(self.star_button)
        self.channel_buttons: list[tuple[QPushButton, str, str]] = []
        for key, url in (
            ("sponsor.github_sponsors", self.options.github_sponsors),
            ("sponsor.ko_fi", self.options.ko_fi),
            ("sponsor.buy_me_a_coffee", self.options.buy_me_a_coffee),
        ):
            if url:
                button = QPushButton()
                button.clicked.connect(lambda _checked=False, target=url: self._open(target))
                self.links.addWidget(button)
                self.channel_buttons.append((button, key, url))
        self.links.addStretch()
        layout.addLayout(self.links)

        self.voluntary = QLabel()
        self.voluntary.setWordWrap(True)
        self.voluntary.setObjectName("muted")
        layout.addWidget(self.voluntary)
        outer.addWidget(panel)
        self.retranslate_ui()
        service.language_changed.connect(self.retranslate_ui)

    @staticmethod
    def _open(url: str) -> None:
        if url:
            QDesktopServices.openUrl(QUrl(url))

    def retranslate_ui(self, _locale: str | None = None) -> None:
        tr = self.service.tr
        self.title.setText(tr("sponsor.title"))
        self.message.setText(tr("sponsor.message"))
        self.star_button.setText(tr("sponsor.star"))
        self.voluntary.setText(tr("sponsor.voluntary"))
        for label, key in self.payment_cards:
            label.setText(tr(key))
        for button, key, _url in self.channel_buttons:
            button.setText(tr(key))
