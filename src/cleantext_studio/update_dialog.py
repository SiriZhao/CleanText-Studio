"""Accessible update details dialog with text-only release notes."""

from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from cleantext_studio.i18n import I18nService
from cleantext_studio.update_service import UpdateResult, UpdateStatus


class UpdateDialog(QDialog):
    check_requested = Signal()
    cancel_requested = Signal()
    skip_requested = Signal()
    remind_later_requested = Signal()

    def __init__(
        self,
        service: I18nService,
        current_version: str,
        parent: QWidget | None = None,
        *,
        test_preview: bool = False,
    ) -> None:
        super().__init__(parent)
        self.service = service
        self.current_version = current_version
        self.update_result: UpdateResult | None = None
        self.setObjectName("updateDialog")
        self.setWindowTitle(service.tr("update.title"))
        self.resize(600, 490)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        heading = QHBoxLayout()
        self.title = QLabel()
        self.title.setObjectName("pageTitle")
        heading.addWidget(self.title, 1)
        if test_preview:
            self.test_badge = QLabel("TEST SCENARIO")
            self.test_badge.setObjectName("warningBadge")
            heading.addWidget(self.test_badge)
        layout.addLayout(heading)

        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setObjectName("paneTitle")
        layout.addWidget(self.status)
        self.version_info = QLabel()
        self.version_info.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.version_info.setWordWrap(True)
        layout.addWidget(self.version_info)
        self.release_date = QLabel()
        layout.addWidget(self.release_date)
        self.notes = QPlainTextEdit()
        self.notes.setReadOnly(True)
        self.notes.setAccessibleName(service.tr("update.notes"))
        self.notes.setPlaceholderText(service.tr("update.no_notes"))
        layout.addWidget(self.notes, 1)

        self.package_info = QLabel()
        self.package_info.setWordWrap(True)
        layout.addWidget(self.package_info)

        rule = QFrame()
        rule.setFrameShape(QFrame.Shape.HLine)
        rule.setObjectName("workspaceDivider")
        layout.addWidget(rule)
        buttons = QHBoxLayout()
        self.check_button = QPushButton()
        self.check_button.clicked.connect(self.check_requested)
        buttons.addWidget(self.check_button)
        self.download_button = QPushButton()
        self.download_button.setObjectName("primary")
        self.download_button.clicked.connect(self.open_download)
        buttons.addWidget(self.download_button)
        self.release_button = QPushButton()
        self.release_button.clicked.connect(self.open_release)
        buttons.addWidget(self.release_button)
        self.checksum_button = QPushButton()
        self.checksum_button.clicked.connect(self.open_checksum)
        buttons.addWidget(self.checksum_button)
        layout.addLayout(buttons)

        lower = QHBoxLayout()
        self.remind_button = QPushButton()
        self.remind_button.clicked.connect(self.remind_later_requested)
        lower.addWidget(self.remind_button)
        self.skip_button = QPushButton()
        self.skip_button.clicked.connect(self.skip_requested)
        lower.addWidget(self.skip_button)
        self.cancel_button = QPushButton()
        self.cancel_button.clicked.connect(self.cancel_requested)
        lower.addWidget(self.cancel_button)
        lower.addStretch()
        self.close_button = QPushButton()
        self.close_button.clicked.connect(self.accept)
        lower.addWidget(self.close_button)
        layout.addLayout(lower)

        service.language_changed.connect(self.retranslate_ui)
        self.retranslate_ui()

    def retranslate_ui(self, _locale: str | None = None) -> None:
        tr = self.service.tr
        self.setWindowTitle(tr("update.title"))
        self.title.setText(tr("update.title"))
        self.check_button.setText(tr("update.check"))
        self.download_button.setText(tr("update.download"))
        self.release_button.setText(tr("update.release"))
        self.checksum_button.setText(tr("update.checksum"))
        self.remind_button.setText(tr("update.later"))
        self.skip_button.setText(tr("update.skip"))
        self.cancel_button.setText(tr("dialog.cancel"))
        self.close_button.setText(tr("dialog.close"))
        if self.update_result is None:
            self.status.setText(tr("update.ready"))
            self.version_info.setText(tr("update.current", version=self.current_version))
            self.release_date.clear()
            self.notes.clear()
            self.package_info.clear()

    def set_checking(self, checking: bool) -> None:
        self.check_button.setEnabled(not checking)
        self.cancel_button.setVisible(checking)
        if checking:
            self.status.setText(self.service.tr("update.checking"))

    def show_result(self, result: UpdateResult) -> None:
        self.update_result = result
        tr = self.service.tr
        status_keys = {
            UpdateStatus.AVAILABLE: "update.available",
            UpdateStatus.LATEST: "update.latest",
            UpdateStatus.SKIPPED: "update.skipped",
            UpdateStatus.SNOOZED: "update.snoozed",
            UpdateStatus.OFFLINE: "update.offline",
            UpdateStatus.RATE_LIMITED: "update.rate_limited",
            UpdateStatus.FAILED: "update.failed",
            UpdateStatus.CANCELLED: "update.cancelled",
        }
        self.status.setText(tr(status_keys[result.status]))
        release = result.release
        if release is None:
            self.version_info.setText(tr("update.current", version=self.current_version))
            self.release_date.clear()
            self.notes.clear()
            self.package_info.clear()
        else:
            self.version_info.setText(tr(
                "update.versions",
                current=self.current_version,
                latest=release.version,
            ))
            try:
                date = datetime.fromisoformat(release.published_at.replace("Z", "+00:00"))
                self.release_date.setText(tr("update.published", date=date.date().isoformat()))
            except ValueError:
                self.release_date.clear()
            self.notes.setPlainText(release.notes)
            self.package_info.setText(
                tr("update.package", name=result.recommended_asset.name)
                if result.recommended_asset
                else tr("update.no_package")
            )
        available = result.status in {UpdateStatus.AVAILABLE, UpdateStatus.SKIPPED, UpdateStatus.SNOOZED}
        self.download_button.setVisible(available and result.recommended_asset is not None)
        self.release_button.setVisible(release is not None)
        self.checksum_button.setVisible(available and result.checksum_asset is not None)
        self.remind_button.setVisible(result.status == UpdateStatus.AVAILABLE)
        self.skip_button.setVisible(result.status == UpdateStatus.AVAILABLE)

    def open_download(self) -> None:
        if self.update_result and self.update_result.recommended_asset:
            QDesktopServices.openUrl(QUrl(self.update_result.recommended_asset.url))

    def open_release(self) -> None:
        if self.update_result and self.update_result.release:
            QDesktopServices.openUrl(QUrl(self.update_result.release.url))

    def open_checksum(self) -> None:
        if self.update_result and self.update_result.checksum_asset:
            QDesktopServices.openUrl(QUrl(self.update_result.checksum_asset.url))
