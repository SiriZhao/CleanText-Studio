"""Desktop Document Conversion workbench."""

from __future__ import annotations

import tempfile
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QResizeEvent
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTabWidget,
    QTextBrowser,
    QWidget,
)

from cleantext_studio.converters import (
    ConversionFormat,
    ConversionMode,
    ConversionResult,
    DocumentConverter,
)
from cleantext_studio.document.ast import DocumentTree
from cleantext_studio.document.renderers import PreviewRenderer
from cleantext_studio.exporters import export_docx_tree
from cleantext_studio.ui.workspace import DocumentCard, box, label, row


class ConversionPage(QWidget):
    """Persistent conversion workspace embedded in the main window."""

    def __init__(self, parent: QWidget | None = None, translate: Callable[[str], str] | None = None) -> None:
        super().__init__(parent)
        self._translate = translate or (lambda key: key)
        self.setObjectName("conversionWorkspace")
        self.converter = DocumentConverter()
        self.source_format = ConversionFormat.TEXT
        self.source_path: Path | None = None
        self.conversion_result: ConversionResult | None = None
        self._toolbar_wide: bool | None = None

        root = box(self, (12, 0, 12, 0), 0)
        heading = QWidget()
        heading.setMinimumHeight(66)
        heading_layout = row(heading, (3, 6, 3, 6), 12)
        self.heading = label("pageTitle")
        self.heading.setText(self._translate("workspace.conversion"))
        heading_layout.addWidget(self.heading, 1)
        root.addWidget(heading)

        toolbar = QFrame()
        toolbar.setObjectName("workspaceToolbar")
        self.toolbar_layout = QGridLayout(toolbar)
        self.toolbar_layout.setContentsMargins(8, 8, 8, 8)
        self.toolbar_layout.setHorizontalSpacing(9)
        self.toolbar_layout.setVerticalSpacing(7)
        self.open_button = QPushButton(self._translate("conversion.open"))
        self.open_button.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Fixed,
        )
        self.open_button.clicked.connect(self.open_file)
        self.target = QComboBox()
        self.target.addItem(self._translate("conversion.markdown"), ConversionFormat.MARKDOWN)
        self.target.addItem(self._translate("conversion.txt"), ConversionFormat.TEXT)
        self.target.addItem(self._translate("conversion.docx"), ConversionFormat.DOCX)
        self.target.setMinimumContentsLength(9)
        self.target.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.mode = QComboBox()
        self.mode.addItem(self._translate("conversion.faithful"), ConversionMode.FAITHFUL)
        self.mode.addItem(self._translate("conversion.agent"), ConversionMode.AGENT_READY)
        self.mode.addItem(self._translate("conversion.smart"), ConversionMode.SMART)
        self.mode.setMinimumContentsLength(14)
        self.mode.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.target_label = QLabel(self._translate("conversion.target"))
        self.target_label.setBuddy(self.target)
        self.preset_label = QLabel(self._translate("conversion.preset"))
        self.preset_label.setBuddy(self.mode)
        self.target_group = QWidget()
        target_row = row(self.target_group, (0, 0, 0, 0), 7)
        target_row.addWidget(self.target_label)
        target_row.addWidget(self.target)
        self.preset_group = QWidget()
        preset_row = row(self.preset_group, (0, 0, 0, 0), 7)
        preset_row.addWidget(self.preset_label)
        preset_row.addWidget(self.mode)
        self.convert_button = QPushButton(self._translate("conversion.convert"))
        self.convert_button.setObjectName("primary")
        self.convert_button.clicked.connect(self.convert)
        self.save_button = QPushButton(self._translate("conversion.save"))
        self.save_button.clicked.connect(self.save_result)
        self.toolbar_layout.addWidget(self.open_button, 0, 0)
        self.toolbar_layout.addWidget(self.target_group, 0, 1)
        self.toolbar_layout.addWidget(self.preset_group, 0, 2)
        self.toolbar_layout.setColumnStretch(3, 1)
        self.toolbar_layout.addWidget(self.save_button, 0, 4)
        self.toolbar_layout.addWidget(self.convert_button, 0, 5)
        root.addWidget(toolbar)
        root.addSpacing(9)

        panes = QSplitter()
        panes.setObjectName("mainSplitter")
        panes.setHandleWidth(9)
        panes.setChildrenCollapsible(False)
        source_card, result_card = DocumentCard(), DocumentCard()
        self.source_eyebrow = source_card.eyebrow
        self.source_eyebrow.setText(self._translate("workspace.source"))
        self.source_title = source_card.heading
        self.source_title.setText(self._translate("file.untitled"))
        self.source_format_label = QLabel("TXT")
        self.source_format_label.setObjectName("statusMeta")
        source_card.footer_row.addWidget(self.source_format_label)
        self.source_meta = QLabel()
        self.source_meta.setObjectName("statusMeta")
        source_card.footer_row.addStretch()
        source_card.footer_row.addWidget(self.source_meta)

        self.result_eyebrow = result_card.eyebrow
        self.result_eyebrow.setText(self._translate("workspace.result"))
        self.result_heading = result_card.heading
        self.result_heading.setText(self._translate("workspace.document_preview"))
        self.source = ConversionSourceEdit(self)
        self.source.setObjectName("documentEditor")
        self.source.setPlaceholderText(self._translate("conversion.placeholder"))
        self.result_view = QPlainTextEdit()
        self.result_view.setObjectName("documentEditor")
        self.result_view.setReadOnly(True)
        self.preview = QTextBrowser()
        self.preview.setObjectName("documentEditor")
        self.preview.setOpenLinks(False)
        self.preview.setOpenExternalLinks(False)
        self.result_tabs = QTabWidget()
        self.result_tabs.setObjectName("workspaceTabs")
        self.result_tabs.addTab(self.preview, self._translate("workspace.preview"))
        self.result_tabs.addTab(self.result_view, self._translate("workspace.text"))
        source_card.content.addWidget(self.source, 1)
        source_card.content.addWidget(source_card.footer)
        result_card.content.addWidget(self.result_tabs, 1)
        self.result_format = QLabel("MD")
        self.result_format.setObjectName("statusMeta")
        result_card.footer_row.addWidget(self.result_format)
        self.result_meta = QLabel(self._translate("conversion.local"))
        self.result_meta.setObjectName("statusMeta")
        self.result_meta.setWordWrap(True)
        result_card.footer_row.addWidget(self.result_meta, 1)
        result_card.content.addWidget(result_card.footer)
        self.copy_button = QPushButton(self._translate("action.copy"))
        self.copy_button.setEnabled(False)
        self.copy_button.clicked.connect(self.copy_result)
        result_card.header.addWidget(self.copy_button)
        self.save_button.setEnabled(False)
        panes.addWidget(source_card)
        panes.addWidget(result_card)
        panes.setSizes([560, 560])
        root.addWidget(panes, 1)
        self.notice = self.result_meta
        self.source.textChanged.connect(self._invalidate_result)
        self.source.textChanged.connect(self._update_source_meta)
        self.target.currentIndexChanged.connect(self._invalidate_result)
        self.mode.currentIndexChanged.connect(self._invalidate_result)
        self.retranslate()

    def _update_source_meta(self) -> None:
        self.source_meta.setText(f"{len(self.source.toPlainText()):n} · UTF-8")

    def _invalidate_result(self, *_: object) -> None:
        self.conversion_result = None
        self.preview.clear()
        self.result_view.clear()
        self.save_button.setEnabled(False)
        self.copy_button.setEnabled(False)
        self.result_format.setText(self.target.currentText())
        self.result_meta.setText(self._translate("conversion.local"))

    def set_translator(self, translate: Callable[[str], str]) -> None:
        self._translate = translate
        self.retranslate()

    def retranslate(self) -> None:
        self.heading.setText(self._translate("workspace.conversion"))
        self.source_eyebrow.setText(self._translate("workspace.source"))
        self.result_eyebrow.setText(self._translate("workspace.result"))
        self.result_heading.setText(self._translate("workspace.document_preview"))
        self.open_button.setText(self._translate("conversion.open"))
        self.source.setPlaceholderText(self._translate("conversion.placeholder"))
        self.source.setAccessibleName(self._translate("workspace.source"))
        self.preview.setAccessibleName(self._translate("workspace.preview"))
        self.result_view.setAccessibleName(self._translate("workspace.text"))
        if self.source_path is None:
            self.source_title.setText(self._translate("file.untitled"))
        self.target_label.setText(self._translate("conversion.target"))
        self.preset_label.setText(self._translate("conversion.preset"))
        self._set_combo_labels(
            self.target,
            (
                (self._translate("conversion.markdown"), ConversionFormat.MARKDOWN),
                (self._translate("conversion.txt"), ConversionFormat.TEXT),
                (self._translate("conversion.docx"), ConversionFormat.DOCX),
            ),
        )
        self._set_combo_labels(
            self.mode,
            (
                (self._translate("conversion.faithful"), ConversionMode.FAITHFUL),
                (self._translate("conversion.agent"), ConversionMode.AGENT_READY),
                (self._translate("conversion.smart"), ConversionMode.SMART),
            ),
        )
        self.convert_button.setText(self._translate("conversion.convert"))
        self.save_button.setText(self._translate("conversion.save"))
        self.copy_button.setText(self._translate("action.copy"))
        self.result_tabs.setTabText(0, self._translate("workspace.preview"))
        self.result_tabs.setTabText(1, self._translate("workspace.text"))
        if self.conversion_result is None:
            self.result_meta.setText(self._translate("conversion.local"))
        else:
            self._show_success()
        self.result_format.setText(self.target.currentText())
        self.reflow_toolbar()

    @staticmethod
    def _set_combo_labels(combo: QComboBox, values: tuple[tuple[str, object], ...]) -> None:
        current = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        for text, value in values:
            combo.addItem(text, value)
        combo.setCurrentIndex(combo.findData(current))
        combo.blockSignals(False)

    def reflow_toolbar(self) -> None:
        controls = (
            self.open_button, self.target_group, self.preset_group,
            self.save_button, self.convert_button,
        )
        widths = [control.sizeHint().width() for control in controls]
        wide = self.width() - 40 >= sum(widths) + 45
        if wide == self._toolbar_wide:
            return
        self._toolbar_wide = wide
        for widget in controls:
            self.toolbar_layout.removeWidget(widget)
        for column in range(6):
            self.toolbar_layout.setColumnStretch(column, 0)
        if wide:
            self.toolbar_layout.addWidget(self.open_button, 0, 0)
            self.toolbar_layout.addWidget(self.target_group, 0, 1)
            self.toolbar_layout.addWidget(self.preset_group, 0, 2)
            self.toolbar_layout.addWidget(self.save_button, 0, 4)
            self.toolbar_layout.addWidget(self.convert_button, 0, 5)
            self.toolbar_layout.setColumnStretch(3, 1)
        else:
            self.toolbar_layout.addWidget(self.open_button, 0, 0, Qt.AlignmentFlag.AlignLeading)
            self.toolbar_layout.addWidget(self.target_group, 0, 1, 1, 2, Qt.AlignmentFlag.AlignLeading)
            self.toolbar_layout.addWidget(self.preset_group, 1, 0, 1, 3, Qt.AlignmentFlag.AlignLeading)
            self.toolbar_layout.addWidget(self.save_button, 2, 1, Qt.AlignmentFlag.AlignTrailing)
            self.toolbar_layout.addWidget(self.convert_button, 2, 2, Qt.AlignmentFlag.AlignTrailing)
            self.toolbar_layout.setColumnStretch(0, 1)

    def resizeEvent(self, event: QResizeEvent) -> None:
        super().resizeEvent(event)
        self.reflow_toolbar()

    def open_file(self) -> None:
        name, _ = QFileDialog.getOpenFileName(self, self._translate("conversion.open"), "", "Documents (*.md *.markdown *.txt *.docx *.doc)")
        if not name:
            return
        self.load_path(Path(name))

    def load_path(self, path: Path) -> None:
        self.source_path = path
        self.source_title.setText(path.name)
        suffix = path.suffix.casefold()
        try:
            if suffix in {".md", ".markdown"}:
                self.source_format = ConversionFormat.MARKDOWN
                self.source.setPlainText(path.read_text(encoding="utf-8-sig"))
            elif suffix == ".txt":
                self.source_format = ConversionFormat.TEXT
                self.source.setPlainText(path.read_text(encoding="utf-8-sig"))
            elif suffix == ".docx":
                with tempfile.TemporaryDirectory(prefix="cleantext-docx-") as temp:
                    target = Path(temp) / f"{path.stem}.md"
                    imported = self.converter.convert_file(path, target)
                self.source_format = ConversionFormat.MARKDOWN
                self.source.setPlainText(imported.content or "")
            else:
                with tempfile.TemporaryDirectory(prefix="cleantext-doc-") as temp:
                    target = Path(temp) / f"{path.stem}.md"
                    result = self.converter.convert_file(path, target)
                    self.source_format = ConversionFormat.MARKDOWN
                    self.source.setPlainText(result.content or target.read_text(encoding="utf-8"))
            self.source_format_label.setText(suffix.lstrip(".").upper())
            self.source_meta.setText(f"{path.stat().st_size / 1024:.1f} KB")
            self.result_meta.setText(self._translate("conversion.local"))
        except Exception as error:
            self.source.clear()
            self.source_meta.clear()
            self.result_meta.setText(str(error))

    def convert(self) -> None:
        target = self.target.currentData()
        mode = self.mode.currentData()
        try:
            converted = self.converter.convert_text(
                self.source.toPlainText(), self.source_format, target, mode
            )
        except ValueError as error:
            self.conversion_result = None
            self.notice.setText(str(error))
            return
        self.conversion_result = converted
        self.result_view.setPlainText(converted.content or "")
        if converted.tree is not None:
            self.preview.setHtml(PreviewRenderer().render(converted.tree))
            self.result_tabs.setCurrentIndex(0)
        elif target == ConversionFormat.MARKDOWN:
            self.preview.setMarkdown(converted.content or "")
            self.result_tabs.setCurrentIndex(0)
        else:
            self.preview.setPlainText(converted.content or "")
            self.result_tabs.setCurrentIndex(1)
        self.save_button.setEnabled(True)
        has_text = bool(converted.content)
        self.result_tabs.setTabEnabled(1, has_text)
        self.copy_button.setEnabled(has_text)
        self._show_success()

    def copy_result(self) -> None:
        if self.conversion_result and self.conversion_result.content:
            QApplication.clipboard().setText(self.conversion_result.content)

    def _show_success(self) -> None:
        converted = self.conversion_result
        if converted is None:
            return
        warning = (
            " " + "; ".join(converted.warnings)
            if converted.warnings
            else ""
        )
        self.result_meta.setText(self._translate("conversion.converted") + warning)

    def save_result(self) -> None:
        result = self.conversion_result
        if result is None:
            self.convert()
            result = self.conversion_result
        if result is None:
            return
        target = result.target_format
        suffix = ".md" if target == ConversionFormat.MARKDOWN else ".txt" if target == ConversionFormat.TEXT else ".docx"
        name, _ = QFileDialog.getSaveFileName(self, self._translate("conversion.save"), f"converted{suffix}", f"{suffix[1:].upper()} (*{suffix})")
        if not name:
            return
        path = Path(name)
        try:
            if target == ConversionFormat.DOCX:
                tree = result.tree
                if isinstance(tree, DocumentTree):
                    export_docx_tree(tree, path)
                else:
                    raise ValueError("DOCX conversion tree is unavailable")
            else:
                path.write_text(result.content or "", encoding="utf-8", newline="\n")
            self.notice.setText(f"{self._translate('conversion.save')}: {path.name}")
        except (OSError, ValueError) as error:
            self.notice.setText(str(error))


class ConversionSourceEdit(QPlainTextEdit):
    def __init__(self, page: ConversionPage) -> None:
        super().__init__(page)
        self.page = page
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        mime = event.mimeData()
        if mime.hasUrls() and any(url.isLocalFile() for url in mime.urls()):
            event.acceptProposedAction()
            return
        super().dragEnterEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        urls = event.mimeData().urls()
        local = next((url.toLocalFile() for url in urls if url.isLocalFile()), "")
        if local:
            self.page.load_path(Path(local))
            event.acceptProposedAction()
            return
        super().dropEvent(event)
