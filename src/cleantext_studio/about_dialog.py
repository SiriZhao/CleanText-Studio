"""Structured About dialog with immutable project facts."""

from __future__ import annotations

import platform

import PySide6
from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from cleantext_studio import __version__
from cleantext_studio.about_view_model import HOMEPAGE_URL, AboutViewModel
from cleantext_studio.i18n import I18nService
from cleantext_studio.platform import resource_path
from cleantext_studio.support import SupportPopover
from cleantext_studio.ui.workspace import box, label, row

REPOSITORY = HOMEPAGE_URL


def version_information(service: I18nService | None = None) -> str:
    if service is None:
        version = f"v{__version__}"
        developer = "SiriZhao"
        license_name = "MIT License"
        version_label, developer_label, license_label, homepage_label = (
            "Version", "Developer", "License", "Project homepage",
        )
    else:
        model = AboutViewModel.from_service(service)
        version, developer, license_name = model.version, model.developer, model.license_name
        version_label = service.tr("about.version")
        developer_label = service.tr("about.developer")
        license_label = service.tr("about.license")
        homepage_label = service.tr("about.homepage")
    return "\n".join((
        "CleanText Studio",
        f"{version_label}: {version}",
        f"{developer_label}: {developer}",
        f"{license_label}: {license_name}",
        f"{homepage_label}: {REPOSITORY}",
        f"Python {platform.python_version()} · PySide6 {PySide6.__version__}",
    ))


class AboutDialog(QDialog):
    """Render immutable facts separately from localized explanatory copy."""

    def __init__(self, service: I18nService, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.service = service
        self.setObjectName("workspaceDialog")
        self.resize(520, 492)
        outer = box(self, (8, 8, 8, 8), 0)
        surface = QFrame()
        surface.setObjectName("aboutSurface")
        outer.addWidget(surface)
        layout = box(surface, (18, 16, 18, 16), 12)
        header = QWidget()
        header_row = row(header, (0, 0, 0, 0), 11)
        logo = QLabel()
        logo.setPixmap(QIcon(str(resource_path("assets", "icon.png"))).pixmap(QSize(42, 42), self.devicePixelRatioF()))
        header_row.addWidget(logo)
        brand = QWidget()
        brand_column = box(brand, (0, 0, 0, 0), 3)
        self.title = label("eyebrow")
        self.title.setWordWrap(True)
        brand_column.addWidget(self.title)
        self.subtitle = label("pageTitle")
        brand_column.addWidget(self.subtitle)
        header_row.addWidget(brand, 1)
        self.close_button = QPushButton()
        header_row.addWidget(self.close_button)
        layout.addWidget(header)

        self.intro = label("muted")
        self.intro.setWordWrap(True)
        layout.addWidget(self.intro)
        self.quick_title = label("paneTitle")
        self.quick_start = label("muted")
        self.quick_start.setWordWrap(True)
        layout.addWidget(self._section(self.quick_title, self.quick_start))
        self.privacy_title = label("paneTitle")
        self.explanation = label("muted")
        self.explanation.setWordWrap(True)
        self.explanation.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self._section(self.privacy_title, self.explanation))
        self.facts = label("muted")
        self.facts.setWordWrap(True)
        self.facts.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self._section(self.facts))

        links = QWidget()
        links_row = row(links, (0, 0, 0, 0), 12)
        self.home = QLabel()
        self.home.setOpenExternalLinks(True)
        self.license_button = QPushButton()
        self.copy = QPushButton()
        self.support_button = QPushButton()
        self.guide = QLabel()
        self.download = QLabel()
        self.web = QLabel()
        for link in (self.home, self.guide, self.download, self.web):
            link.setOpenExternalLinks(True)
            link.setTextInteractionFlags(Qt.TextInteractionFlag.LinksAccessibleByKeyboard | Qt.TextInteractionFlag.LinksAccessibleByMouse)
            links_row.addWidget(link)
        links_row.addStretch()
        layout.addWidget(links)
        controls = QWidget()
        buttons = row(controls, (0, 0, 0, 0), 6)
        for button in (self.license_button, self.copy, self.support_button):
            buttons.addWidget(button)
        buttons.addStretch()
        layout.addWidget(controls)
        self.notice = label("muted")
        layout.addWidget(self.notice)
        self.license_button.clicked.connect(self.show_license)
        self.copy.clicked.connect(self.copy_version_information)
        self.support_button.clicked.connect(self.show_support)
        self.close_button.clicked.connect(self.accept)
        service.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()

    @staticmethod
    def _section(*widgets: QLabel) -> QFrame:
        section = QFrame()
        section.setObjectName("aboutSection")
        layout = box(section, (0, 10, 0, 0), 6)
        for widget in widgets:
            layout.addWidget(widget)
        return section

    def retranslate_ui(self, _locale: str | None = None) -> None:
        model = AboutViewModel.from_service(self.service)
        tr = self.service.tr
        self.setWindowTitle(tr("about.title"))
        self.title.setText(tr("about.title"))
        self.subtitle.setText(model.product_name)
        self.intro.setText(model.description)
        self.quick_title.setText(tr("help.quick_start.title"))
        self.privacy_title.setText(tr("workspace.local"))
        for target, url, key in (
            (self.guide, f"{REPOSITORY}/blob/main/docs/USER_GUIDE.md", "help.title"),
            (self.download, f"{REPOSITORY}/releases", "workspace.download"),
            (self.web, "https://sirizhao.github.io/CleanText-Studio/", "workspace.web"),
        ):
            target.setText(f'<a href="{url}">{tr(key)}</a>')
        self.facts.setText("\n".join((
            f"{tr('about.version')}: {model.version}",
            f"{tr('about.developer')}: {model.developer}",
            f"{tr('about.homepage')}: {model.homepage_url}",
            model.copyright_text,
            f"{tr('about.license')}: {model.license_name}",
        )))
        self.explanation.setText("\n\n".join((
            model.local_processing, model.ai_processing,
            model.privacy, model.disclaimer,
        )))
        self.quick_start.setText(tr("help.quick_start.body"))
        self.home.setText(f'<a href="{REPOSITORY}">GitHub</a>')
        self.license_button.setText(model.license_name)
        self.copy.setText(tr("about.copy_version"))
        self.support_button.setText(tr("sponsor.open"))
        self.close_button.setText(tr("dialog.close"))
        self.notice.clear()

    def copy_version_information(self) -> None:
        QApplication.clipboard().setText(version_information(self.service))
        self.notice.setText(self.service.tr("about.copy_version"))

    def show_license(self) -> None:
        path = resource_path("LICENSE")
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            QMessageBox.warning(self, "MIT License", self.service.tr("about.license_message"))
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("MIT License")
        dialog.resize(720, 560)
        layout = QVBoxLayout(dialog)
        viewer = QPlainTextEdit(text)
        viewer.setReadOnly(True)
        layout.addWidget(viewer)
        close = QPushButton(self.service.tr("dialog.close"))
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    def show_support(self) -> None:
        dialog = SupportPopover(self.service, self)
        dialog.adjustSize()
        dialog.move(self.mapToGlobal(self.rect().center()) - dialog.rect().center())
        dialog.show()

    def open_repository(self) -> None:
        if not QDesktopServices.openUrl(QUrl(REPOSITORY)):
            QMessageBox.warning(
                self, self.service.tr("dialog.error"),
                self.service.tr("about.open_failed", repository=REPOSITORY),
            )
